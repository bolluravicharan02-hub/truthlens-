/**
 * Sketch of the future extension worker.
 * Not packaged for the store — documents the API contract.
 */
const API_BASE = "http://localhost:8000";

chrome.runtime?.onInstalled?.addListener?.(() => {
  chrome.contextMenus?.create?.({
    id: "truthlens-verify",
    title: "Verify with TruthLens",
    contexts: ["selection"],
  });
});

chrome.contextMenus?.onClicked?.addListener?.(async (info, tab) => {
  if (info.menuItemId !== "truthlens-verify" || !info.selectionText) return;
  const res = await fetch(`${API_BASE}/api/analyze`, {
    method: "POST",
    headers: { "Content-Type": "application/json", "X-Session-Id": "extension" },
    body: JSON.stringify({
      text: info.selectionText,
      url: info.pageUrl || tab?.url,
      extension: true,
    }),
  });
  const data = await res.json();
  if (data.id && tab?.id) {
    chrome.tabs.create({ url: `http://localhost:5173/results/${data.id}` });
  }
});
