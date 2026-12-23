document.querySelectorAll(".citation button").forEach((button) => {
  if (!navigator.clipboard?.writeText) return;
  button.hidden = false;
  button.addEventListener("click", async () => {
    const code = button.nextElementSibling.querySelector("code");
    try {
      await navigator.clipboard.writeText(code.textContent);
      button.textContent = "Copied";
    } catch {
      window.getSelection().selectAllChildren(code);
      button.textContent = "Selected";
    }
    setTimeout(() => { button.textContent = "Copy"; }, 2000);
  });
});

const links = Array.from(document.querySelectorAll('nav a[href^="#"]'));
const sections = links.map((link) => document.querySelector(link.hash));
const header = document.querySelector(".masthead");
let current = -1;

function markCurrentSection() {
  const threshold = header.offsetHeight + 72;
  const index = sections.reduce((active, section, i) =>
    section.getBoundingClientRect().top <= threshold ? i : active, 0);
  if (index === current) return;
  links[current]?.removeAttribute("aria-current");
  links[index].setAttribute("aria-current", "location");
  current = index;
}

markCurrentSection();
window.addEventListener("scroll", markCurrentSection, { passive: true });
window.addEventListener("resize", markCurrentSection);
