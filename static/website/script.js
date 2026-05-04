AOS.init({
  duration: 900,
  once: true,
  offset: 80
});

const nav = document.getElementById('mainNav');
const backToTop = document.getElementById('backToTop');

function onScrollUI() {
  if (window.scrollY > 40) {
    nav.classList.add('scrolled');
  } else {
    nav.classList.remove('scrolled');
  }

  if (window.scrollY > 500) {
    backToTop.classList.add('show');
  } else {
    backToTop.classList.remove('show');
  }
}

window.addEventListener('scroll', onScrollUI);
onScrollUI();

backToTop.addEventListener('click', () => {
  window.scrollTo({ top: 0, behavior: 'smooth' });
});
