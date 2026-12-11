const form = document.getElementById("shorten-form");
const input = document.getElementById("url");
const errorText = document.getElementById("error");
const result = document.getElementById("result");
const resultLink = document.getElementById("result-link");
const copyButton = document.getElementById("copy");
const table = document.getElementById("links");
const tableBody = table.querySelector("tbody");
const emptyText = document.getElementById("empty");

function makeLink(url, text) {
  const a = document.createElement("a");
  a.href = url;
  a.textContent = text;
  a.target = "_blank";
  return a;
}

// Using textContent/append (not innerHTML) so a URL can't inject HTML.
function addCell(row, content) {
  const cell = document.createElement("td");
  cell.append(content);
  row.append(cell);
  return cell;
}

async function loadLinks() {
  const response = await fetch("/api/links");
  const links = await response.json();

  tableBody.innerHTML = "";
  for (const link of links) {
    const row = document.createElement("tr");
    addCell(row, makeLink(link.short_url, link.code));
    const urlCell = addCell(row, link.url);
    urlCell.className = "url";
    urlCell.title = link.url;
    addCell(row, link.clicks).className = "number";
    addCell(row, new Date(link.created_at).toLocaleString());
    tableBody.append(row);
  }

  table.hidden = links.length === 0;
  emptyText.hidden = links.length > 0;
}

form.addEventListener("submit", async (event) => {
  event.preventDefault();
  errorText.hidden = true;
  result.hidden = true;

  const response = await fetch("/api/links", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ url: input.value }),
  });

  if (!response.ok) {
    errorText.textContent = "Please enter a valid http or https URL.";
    errorText.hidden = false;
    return;
  }

  const link = await response.json();
  resultLink.href = link.short_url;
  resultLink.textContent = link.short_url;
  copyButton.textContent = "Copy";
  result.hidden = false;
  form.reset();
  loadLinks();
});

copyButton.addEventListener("click", async () => {
  await navigator.clipboard.writeText(resultLink.href);
  copyButton.textContent = "Copied!";
});

document.getElementById("refresh").addEventListener("click", loadLinks);

loadLinks();
