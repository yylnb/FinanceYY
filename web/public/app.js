const shell = document.querySelector('#app-shell');
const sidebar = document.querySelector('#sidebar');
const pageColumn = document.querySelector('#page-column');
const openButton = document.querySelector('#sidebar-open');
const closeButton = document.querySelector('#sidebar-close');
const overlay = document.querySelector('#sidebar-overlay');
const mobileQuery = window.matchMedia('(max-width: 859px)');

let lastFocusedElement = null;

function focusableElements() {
  return [...sidebar.querySelectorAll('a[href], button:not([disabled]), summary')]
    .filter((element) => element.getClientRects().length > 0);
}

function isOpen() {
  return shell.classList.contains('nav-open');
}

function updateAccessibility() {
  const mobile = mobileQuery.matches;
  sidebar.setAttribute('aria-hidden', mobile && !isOpen() ? 'true' : 'false');
  sidebar.inert = mobile && !isOpen();
  sidebar.setAttribute('role', mobile ? 'dialog' : 'complementary');
  if (mobile && isOpen()) {
    sidebar.setAttribute('aria-modal', 'true');
  } else {
    sidebar.removeAttribute('aria-modal');
  }
  openButton.setAttribute('aria-expanded', isOpen() ? 'true' : 'false');
  pageColumn.inert = mobile && isOpen();
}

function openNavigation() {
  if (!mobileQuery.matches || isOpen()) return;
  lastFocusedElement = document.activeElement;
  overlay.hidden = false;
  shell.classList.add('nav-open');
  document.body.classList.add('navigation-open');
  updateAccessibility();
  closeButton.focus();
}

function closeNavigation({ restoreFocus = true } = {}) {
  if (!isOpen()) return;
  shell.classList.remove('nav-open');
  document.body.classList.remove('navigation-open');
  overlay.hidden = true;
  updateAccessibility();
  if (restoreFocus && lastFocusedElement instanceof HTMLElement) {
    lastFocusedElement.focus();
  }
}

function trapFocus(event) {
  if (event.key !== 'Tab' || !isOpen()) return;
  const elements = focusableElements();
  if (!elements.length) return;

  const first = elements[0];
  const last = elements[elements.length - 1];
  if (event.shiftKey && document.activeElement === first) {
    event.preventDefault();
    last.focus();
  } else if (!event.shiftKey && document.activeElement === last) {
    event.preventDefault();
    first.focus();
  }
}

openButton.addEventListener('click', openNavigation);
closeButton.addEventListener('click', () => closeNavigation());
overlay.addEventListener('click', () => closeNavigation());
sidebar.addEventListener('keydown', trapFocus);

sidebar.querySelectorAll('a[href]').forEach((link) => {
  link.addEventListener('click', () => closeNavigation({ restoreFocus: false }));
});

document.addEventListener('keydown', (event) => {
  if (event.key === 'Escape' && isOpen()) {
    closeNavigation();
  }
});

mobileQuery.addEventListener('change', () => {
  if (!mobileQuery.matches) {
    closeNavigation({ restoreFocus: false });
    overlay.hidden = true;
  }
  updateAccessibility();
});

updateAccessibility();
