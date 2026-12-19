const el = selector => document.querySelector(selector);
const number = n => n.toLocaleString("en-US");
function add(parent, tag, value) {
  const node = document.createElement(tag);
  node.textContent = value;
  parent.append(node);
  return node;
}
async function loadDashboard() {
  const response = await fetch("/api/dashboard");
  if (!response.ok) throw Error();
  const data = await response.json();
  for (const [label, value] of [
    ["Stock value", "PKR " + number(data.value)], ["Below minimum", data.low + " items"],
    ["Purchase orders", data.orders], ["Total purchases", "PKR " + number(data.spend)]
  ]) add(add(el("#metrics"), "article", label), "strong", value);
  for (const item of data.items) {
    const row = add(el("#items"), "tr", "");
    for (const key of ["product","qty","threshold"]) add(row, "td", item[key]);
    const cell = add(row,"td", "");
    if (item.shortage) add(cell,"em",item.shortage);
    else cell.textContent = "—";
  }
  for (const vendor of data.vendors) {
    const row = add(el("#vendors"),"div",vendor.vendor);
    add(row,"span",number(vendor.spend));
    const bar = add(row,"progress","");
    bar.max = data.vendors[0].spend;
    bar.value = vendor.spend;
    bar.setAttribute("aria-label",vendor.vendor);
  }
}
let busy = false;
async function ask(question) {
  if (busy || !question.trim()) return;
  busy = true;
  el("#answer").textContent = "Checking reports…";
  try {
    const response = await fetch("/api/chat", {
      method:"POST", headers:{"Content-Type":"application/json"}, body:JSON.stringify({question})
    });
    if (!response.ok) throw Error();
    const data = await response.json();
    el("#mode").textContent = data.mode;
    el("#answer").textContent = data.answer + (data.note ? "\nAI suggestion — " + data.note : "");
  } catch {
    el("#answer").textContent = "Could not read the report. Check the server and retry.";
  } finally { busy = false; }
}
el("form").onsubmit = event => { event.preventDefault(); ask(el("input").value); };
for (const button of document.querySelectorAll("#prompts button")) {
  button.onclick = () => { el("input").value = button.textContent; ask(button.textContent); };
}
loadDashboard().catch(() => { el("#answer").textContent = "Report loading failed. Restart the server."; });
