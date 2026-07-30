const year = document.getElementById("year");
const revealItems = document.querySelectorAll(".reveal");
const magneticItems = document.querySelectorAll(".magnetic");

if (year) {
  year.textContent = new Date().getFullYear();
}

if ("IntersectionObserver" in window) {
  const observer = new IntersectionObserver(
    (entries) => {
      entries.forEach((entry) => {
        if (entry.isIntersecting) {
          entry.target.classList.add("in-view");
          observer.unobserve(entry.target);
        }
      });
    },
    {
      threshold: 0.2,
      rootMargin: "0px 0px -8% 0px",
    }
  );

  revealItems.forEach((item) => observer.observe(item));
} else {
  revealItems.forEach((item) => item.classList.add("in-view"));
}

const reduceMotion = window.matchMedia("(prefers-reduced-motion: reduce)").matches;

if (!reduceMotion) {
  magneticItems.forEach((item) => {
    let bounds;

    const reset = () => {
      item.style.transform = "translate3d(0, 0, 0)";
    };

    item.addEventListener("mousemove", (event) => {
      bounds = item.getBoundingClientRect();
      const offsetX = event.clientX - bounds.left - bounds.width / 2;
      const offsetY = event.clientY - bounds.top - bounds.height / 2;
      item.style.transform = `translate3d(${offsetX * 0.08}px, ${offsetY * 0.08}px, 0)`;
    });

    item.addEventListener("mouseleave", reset);
    item.addEventListener("blur", reset);
  });
}
