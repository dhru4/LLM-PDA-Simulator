"""Finite QA action and public stopped-state evidence predicates; no runtime imports."""
FIELDS=('runtime_state','event_sequence','closed','preparation','time_s','events_fired','hmi','logger_active','timeline','trials')
SEQUENCE=(('snapshot','connected'),('media_loss','profile_loss'),('snapshot','post_loss'))
def action_allowed(action,seen):
    if type(action) is not dict or set(action)!={'action','label'} or type(seen) is not set:return False
    if len(seen)>=len(SEQUENCE):return False
    if seen!={label for _,label in SEQUENCE[:len(seen)]}:return False
    return (action['action'],action['label'])==SEQUENCE[len(seen)]
def stopped_empty(row):
    return all(k in row for k in FIELDS) and row['runtime_state']=='empty' and row['closed'] is False and row['preparation']=='NOT_PREPARED' and row['logger_active'] is False and row['timeline'] is False and type(row['trials']) is int and row['trials']==0
def unchanged(before,after):
    return stopped_empty(before) and stopped_empty(after) and all(before[k]==after[k] for k in FIELDS)
