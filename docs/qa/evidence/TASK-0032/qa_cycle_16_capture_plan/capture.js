// Paste into the existing managed Cua REPL after Root review. No launch/import side effect.
// Arguments are explicit for every invocation; no previous output directory is captured.
async function captureWarningPaced(tab, fs, outDir, monotonicNow, startAction) {
  if (!/^D:\/ov\/LLM-PDA-Simulator\/docs\/qa\/evidence\/TASK-0032\/qa_cycle_16_resume[0-9]+\/browser$/.test(outDir)) {
    throw new Error('current_output_path_required');
  }
  const epoch = monotonicNow();
  const wallStart = new Date().toISOString();
  const ledger = [];
  let bytesTotal = 0;
  let stopped = null;
  try {
    // 21 captures at 0, 0.5, ... 10 seconds; two pretrial + one clear image =24 maximum.
    for (let index = 0; index <= 20; index++) {
      const targetMs = index * 500;
      const remainingMs = targetMs - (monotonicNow() - epoch);
      if (remainingMs > 0) await tab.playwright.waitForTimeout(Math.ceil(remainingMs));
      const startMs = monotonicNow() - epoch;
      if (startMs >= 12000) { stopped = 'wall_bound_before_capture'; break; }
      const beforeUtc = new Date().toISOString();
      const bytes = await tab.screenshot({ fullPage: false });
      const endMs = monotonicNow() - epoch;
      const afterUtc = new Date().toISOString();
      // Reserve12MiB for two pretrial images plus the single clear/reset image.
      if (bytes.length > 4 * 1024 * 1024 || bytesTotal + bytes.length > 52 * 1024 * 1024) {
        stopped = 'byte_bound'; break;
      }
      const name = 'warning_paced_' + String(index).padStart(2, '0') + '.jpg';
      await fs.writeFile(outDir + '/' + name, bytes, { flag: 'wx' });
      bytesTotal += bytes.length;
      ledger.push({ name, targetMs, startMs, endMs, beforeUtc, afterUtc, bytes: bytes.length });
      if (endMs >= 12000) { stopped = 'wall_bound_after_capture'; break; }
    }
  } finally {
    await fs.writeFile(outDir + '/warning_paced_ledger.json', JSON.stringify({
      startAction, wallStart, elapsedMs: monotonicNow() - epoch,
      frames: ledger.length, bytesTotal, stopped, ledger,
      timingMeaning: 'Host capture-call brackets, not decoded-frame optical timestamps'
    }, null, 2), { flag: 'wx' });
  }
  return { frames: ledger.length, bytesTotal, stopped, elapsedMs: monotonicNow() - epoch };
}
