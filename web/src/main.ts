import { label, useSoon, type Item } from "./expiry.ts";

const API = "http://127.0.0.1:8000";

const list = document.querySelector("#items") as HTMLUListElement;
const soon = document.querySelector("#soon") as HTMLParagraphElement;
const form = document.querySelector("#add") as HTMLFormElement;

async function refresh() {
  const response = await fetch(`${API}/items`);
  const items: Item[] = await response.json();
  const today = new Date();
  list.replaceChildren(
    ...items.map((item) => {
      const li = document.createElement("li");
      li.textContent = `${item.name} x${item.quantity}: ${label(item, today)}`;
      return li;
    }),
  );
  const urgent = useSoon(items, today);
  soon.textContent = urgent.length
    ? `Use soon: ${urgent.map((item) => item.name).join(", ")}`
    : "Nothing to use up this week.";
}

form.addEventListener("submit", async (event) => {
  event.preventDefault();
  const data = new FormData(form);
  const response = await fetch(`${API}/items`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({
      name: data.get("name"),
      quantity: Number(data.get("quantity") || 1),
      expires: data.get("expires") || null,
    }),
  });
  if (!response.ok) {
    const body = await response.json();
    alert(body.error);
    return;
  }
  form.reset();
  await refresh();
});

refresh();
