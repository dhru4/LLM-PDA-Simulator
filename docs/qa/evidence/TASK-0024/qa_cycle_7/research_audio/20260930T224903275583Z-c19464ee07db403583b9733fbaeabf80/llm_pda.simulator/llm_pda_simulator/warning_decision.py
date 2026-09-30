import copy
from datetime import datetime, timezone

from .condition_model import normalize_condition, validate_condition
from .external_llm_contracts import DecisionProposalV1, canonical_digest
from .research_selection import ResearchSelectionProposal
from .warning_stimuli import resolve_stimuli_to_plan


WARNING_PLAN_SCHEMA = "llm_pda_warning_plan_v1"


def _utc_now():
    return datetime.now(timezone.utc).isoformat(timespec="milliseconds")


def _deep_merge(base, override):
    result = copy.deepcopy(base)
    if not isinstance(override, dict):
        return result
    for key, value in override.items():
        if isinstance(value, dict) and isinstance(result.get(key), dict):
            result[key] = _deep_merge(result[key], value)
        else:
            result[key] = copy.deepcopy(value)
    return result


class WarningDecisionManager:
    """Provider-neutral warning decision boundary.

    M8 produces fixed plans. Future modules can register providers (LLM, RAG,
    rules, personalization models) without changing the HMI or event system.
    Providers implement:

        decide(base_plan, live_state, condition, scopes) -> dict

    The returned dictionary may contain 'message', 'modalities', and optional
    'provider_metadata'. Only scopes authorized by the condition are merged.
    """

    def __init__(self):
        self._providers = {}
        self.last_plan = None

    @property
    def available_provider_ids(self):
        return {"fixed"} | set(self._providers.keys())

    def register_provider(self, provider_id, provider):
        pid = str(provider_id or "").strip()
        if not pid or pid == "fixed":
            raise ValueError("External provider_id must be non-empty and not 'fixed'.")
        synchronous = callable(getattr(provider, "decide", None))
        asynchronous = callable(getattr(provider, "begin", None)) and callable(
            getattr(provider, "poll", None)
        )
        if provider is None or not (synchronous or asynchronous):
            raise ValueError("Provider must implement decide(...) or begin(...)/poll(...).")
        self._providers[pid] = provider

    def unregister_provider(self, provider_id):
        self._providers.pop(str(provider_id), None)

    def provider(self, provider_id):
        return self._providers.get(str(provider_id))

    def _base_plan(self, condition, simulation_time_s, source):
        warning = condition["warning"]
        return {
            "schema": WARNING_PLAN_SCHEMA,
            "condition_id": condition["condition_id"],
            "created_utc": _utc_now(),
            "simulation_time_s": round(float(simulation_time_s), 6),
            "source": str(source),
            "enabled": bool(warning.get("enabled", False)),
            "message": copy.deepcopy(warning.get("message", {})),
            "modalities": copy.deepcopy(warning.get("modalities", {})),
            "provenance": {
                "decision_provider": "fixed",
                "delivery_source": "fixed",
                "message_source": "fixed",
                "personalize_delivery": False,
                "personalize_message": False,
            },
        }

    def build_plan(self, raw_condition, live_state, simulation_time_s, source="tor"):
        condition = normalize_condition(raw_condition)
        plan = self._base_plan(condition, simulation_time_s, source)
        decision = condition["decision"]
        personalize_delivery = bool(decision.get("personalize_delivery", False))
        personalize_message = bool(decision.get("personalize_message", False))
        provider_id = str(decision.get("provider_id", "fixed")).strip() or "fixed"

        plan["provenance"].update({
            "personalize_delivery": personalize_delivery,
            "personalize_message": personalize_message,
        })

        if not (personalize_delivery or personalize_message):
            self.last_plan = copy.deepcopy(plan)
            return plan

        provider = self._providers.get(provider_id)
        if provider is None:
            raise RuntimeError(
                f"Warning decision provider '{provider_id}' is not registered. "
                "Disable personalization or install/register the provider."
            )

        scopes = {
            "delivery": personalize_delivery,
            "message": personalize_message,
        }
        if callable(getattr(provider, "begin", None)):
            provider.begin(
                base_plan=copy.deepcopy(plan),
                live_state=live_state,
                condition=copy.deepcopy(condition),
                scopes=copy.deepcopy(scopes),
            )
            # External decisions are never converted into a plan until a
            # validated typed completion is drained on the owner thread.
            return None

        response = provider.decide(
            base_plan=copy.deepcopy(plan),
            live_state=copy.deepcopy(live_state or {}),
            condition=copy.deepcopy(condition),
            scopes=copy.deepcopy(scopes),
        )
        if not isinstance(response, dict):
            raise RuntimeError(f"Provider '{provider_id}' returned a non-dictionary decision.")

        if personalize_delivery and isinstance(response.get("modalities"), dict):
            plan["modalities"] = _deep_merge(plan["modalities"], response["modalities"])
            plan["provenance"]["delivery_source"] = provider_id

        if personalize_message and isinstance(response.get("message"), dict):
            plan["message"] = _deep_merge(plan["message"], response["message"])
            plan["provenance"]["message_source"] = provider_id

        plan["provenance"]["decision_provider"] = provider_id
        if isinstance(response.get("provider_metadata"), dict):
            plan["provenance"]["provider_metadata"] = copy.deepcopy(
                response["provider_metadata"]
            )

        self.last_plan = copy.deepcopy(plan)
        return plan

    def complete_external(self, completion, current_condition):
        """Convert one already-gated typed proposal into the sole WarningPlan."""
        proposal = getattr(completion, "proposal", None)
        if isinstance(proposal, ResearchSelectionProposal):
            return self._complete_research_selection(completion, current_condition)
        provider_id = str(getattr(completion, "provider_id", ""))
        if not isinstance(proposal, DecisionProposalV1):
            raise RuntimeError("External completion does not contain a typed proposal.")
        provider = self._providers.get(provider_id)
        if provider is None:
            raise RuntimeError("External completion provider is no longer registered.")
        condition = normalize_condition(current_condition)
        if canonical_digest(condition) != getattr(completion, "condition_digest", None):
            raise RuntimeError("External completion condition is stale.")
        scopes = {
            "delivery": bool(condition["decision"].get("personalize_delivery", False)),
            "message": bool(condition["decision"].get("personalize_message", False)),
        }
        if scopes != dict(getattr(completion, "scopes", {})):
            raise RuntimeError("External completion authorization scopes changed.")
        plan = copy.deepcopy(getattr(completion, "base_plan", {}))
        if plan.get("schema") != WARNING_PLAN_SCHEMA or plan.get("condition_id") != condition["condition_id"]:
            raise RuntimeError("External completion base plan is invalid.")
        values = proposal.to_dict()
        if scopes["delivery"] and "modalities" in values:
            plan["modalities"] = _deep_merge(plan["modalities"], values["modalities"])
            plan["provenance"]["delivery_source"] = provider_id
        if scopes["message"] and "message" in values:
            plan["message"] = _deep_merge(plan["message"], values["message"])
            plan["provenance"]["message_source"] = provider_id
        plan["provenance"]["decision_provider"] = provider_id
        plan["provenance"]["correlation_id"] = str(completion.correlation_id)
        plan["provenance"]["epoch"] = int(completion.epoch)
        plan["provenance"]["condition_digest"] = completion.condition_digest
        if "provider_metadata" in values:
            plan["provenance"]["provider_metadata"] = copy.deepcopy(values["provider_metadata"])

        check = copy.deepcopy(condition)
        check["warning"] = {
            "enabled": bool(plan["enabled"]),
            "message": copy.deepcopy(plan["message"]),
            "modalities": copy.deepcopy(plan["modalities"]),
        }
        errors, _warnings, _normalized = validate_condition(
            check, available_provider_ids=self.available_provider_ids
        )
        if errors:
            raise RuntimeError("External proposal produced an invalid warning plan: " + "; ".join(errors))
        self.last_plan = copy.deepcopy(plan)
        return plan

    def _complete_research_selection(self, completion, current_condition):
        """Resolve only approved IDs on the owner thread; commit after success."""
        condition = normalize_condition(current_condition)
        binding = completion.research_binding
        if binding is None or canonical_digest(condition) != completion.condition_digest:
            raise RuntimeError("Research selection Condition or binding is stale.")
        provider = self._providers.get(completion.provider_id)
        if provider is None:
            raise RuntimeError("Research selection provider is unavailable.")
        if (getattr(provider, "epoch", None) != completion.epoch
                or getattr(provider, "trial_token", None) != completion.trial_token
                or getattr(provider, "_research_binding", None) is not binding):
            raise RuntimeError("Research selection trial identity is stale.")
        scopes = {"message": bool(condition["decision"].get("personalize_message")),
                  "delivery": bool(condition["decision"].get("personalize_delivery"))}
        if scopes != dict(binding.scopes) or scopes != dict(completion.scopes):
            raise RuntimeError("Research selection scopes changed.")
        base = copy.deepcopy(completion.base_plan)
        if base.get("schema") != WARNING_PLAN_SCHEMA or base.get("condition_id") != condition["condition_id"]:
            raise RuntimeError("Research selection base plan is invalid.")
        doc = binding.document()
        mid = (completion.proposal.message_stimulus_id if scopes["message"] else
               doc["baseline_message_id"])
        did = (completion.proposal.delivery_stimulus_id if scopes["delivery"] else
               doc["baseline_delivery_id"])
        if mid not in doc["eligible_message_ids"] or did not in doc["eligible_delivery_ids"]:
            raise RuntimeError("Research selection is outside the frozen approved catalog.")
        plan = resolve_stimuli_to_plan(
            binding.library_snapshot, base, mid, did,
            completion.provider_id if scopes["message"] else "research_binding",
            completion.provider_id if scopes["delivery"] else "research_binding",
            binding.library_snapshot.digest,
        )
        plan["provenance"].update({
            "research_binding_digest": binding.digest,
            "research_catalog_digest": binding.catalog_digest,
            "research_preparation_digest": binding.preparation_digest,
            "research_request_digest": completion.request_digest,
            "research_disclosure_digest": completion.disclosure_digest,
            "research_personalization_kind": doc["personalization_kind"],
            "research_expected_artifacts": copy.deepcopy(doc["expected_artifacts"]),
            "research_provider_claims": completion.proposal.provenance(),
            "selection_validated": True,
        })
        self.last_plan = copy.deepcopy(plan)
        return plan
