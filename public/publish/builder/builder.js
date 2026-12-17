const form = document.getElementById("builder-form");
const preview = document.getElementById("builder-preview");
const starter = document.getElementById("builder-starter");
const status = document.getElementById("builder-status");

async function startBuilder() {
  status.textContent = "Loading the sample page…";
  const response = await fetch(starter.href);
  if (!response.ok) throw new Error("Starter unavailable");

  const page = new DOMParser().parseFromString(await response.text(), "text/html");
  const fields = [
    [form.elements.namedItem("title"), page.querySelector("main > header > h1")],
    [form.elements.namedItem("summary"), page.querySelector("main > header > p")],
    [form.elements.namedItem("about"), page.querySelector("#project + p")],
    [form.elements.namedItem("try"), page.querySelector("#try + p")],
  ];
  const tryLink = page.querySelector('main > header a[href="#try"]');
  const nextSection = page.getElementById("next");
  if (fields.some(([, node]) => !node) || !tryLink || !nextSection) {
    throw new Error("Starter layout unavailable");
  }

  nextSection.closest("section").remove();
  for (const [input, node] of fields) input.value = node.textContent;

  let pageURL;
  function updatePreview() {
    for (const [input, node] of fields) node.textContent = input.value.trim();

    const [[name, heading], [summary], [, about], [, tryText]] = fields;
    name.setCustomValidity(name.value.trim() ? "" : "Enter a project name.");
    summary.setCustomValidity(summary.value.trim() ? "" : "Enter a short description.");
    heading.textContent ||= "Your project";
    page.title = heading.textContent;
    about.closest("section").hidden = !about.textContent;
    tryText.closest("section").hidden = !tryText.textContent;
    tryLink.parentElement.hidden = !tryText.textContent;

    // Preserve the starter's doctype and its license comment after </html>.
    const markup = [...page.childNodes].map((node) => {
      if (node.nodeType === Node.DOCUMENT_TYPE_NODE) return "<!DOCTYPE html>";
      if (node.nodeType === Node.COMMENT_NODE) return `<!--${node.data}-->`;
      return node.outerHTML ?? "";
    }).join("\n");
    if (pageURL) URL.revokeObjectURL(pageURL);
    pageURL = URL.createObjectURL(new Blob([markup], { type: "text/html;charset=utf-8" }));
    preview.src = pageURL;
  }

  form.addEventListener("input", updatePreview);
  form.addEventListener("submit", (event) => {
    event.preventDefault();
    const download = document.createElement("a");
    download.href = pageURL;
    download.download = "index.html";
    download.hidden = true;
    document.body.append(download);
    download.click();
    download.remove();
  });
  updatePreview();
  form.querySelector("fieldset").disabled = false;
  document.getElementById("builder-workspace").hidden = false;
  status.textContent = "";
}

startBuilder().catch(() => {
  status.textContent = "The page builder couldn’t load. Download the original sample or reload to try again.";
});
