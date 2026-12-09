const navigation = document.querySelector('nav');
const menu = document.querySelector('.menu');

function setMenu(open) {
  navigation.classList.toggle('open', open);
  menu.setAttribute('aria-expanded', String(open));
  menu.querySelector('span').textContent = open ? '−' : '+';
}

menu.addEventListener('click', () => setMenu(menu.getAttribute('aria-expanded') === 'false'));
navigation.addEventListener('click', (event) => {
  if (event.target.closest('a')) setMenu(false);
});
document.addEventListener('keydown', (event) => {
  if (event.key === 'Escape' && menu.getAttribute('aria-expanded') === 'true') {
    setMenu(false);
    menu.focus();
  }
});

const services = {
  paid: {
    title: 'Online advertising',
    description: 'Reach buyers through search and social advertising. We plan budgets, set up conversion tracking, and test ads and landing pages against your campaign goals.'
  },
  seo: {
    title: 'SEO and content',
    description: 'Make it easier to find your business in search. We audit your site, research the questions your audience asks, and turn those insights into a practical content plan.'
  },
  social: {
    title: 'Social media and creative',
    description: 'Give your campaigns a voice and a look people recognize. We develop messaging, design creative for each channel, and plan what to publish and when.'
  }
};
const dialog = document.querySelector('dialog');

document.querySelectorAll('[data-service]').forEach((card) => {
  card.addEventListener('click', () => {
    const service = services[card.dataset.service];
    dialog.querySelector('h2').textContent = service.title;
    dialog.querySelector('p').textContent = service.description;
    dialog.showModal();
  });
});
dialog.querySelector('.dialog-contact').addEventListener('click', () => dialog.close());

const form = document.querySelector('#contact form');
const status = form.querySelector('.form-status');
const submit = form.querySelector('button');

form.addEventListener('submit', async (event) => {
  event.preventDefault();
  submit.disabled = true;
  status.textContent = 'Sending…';
  try {
    const response = await fetch(form.action, {
      method: 'POST',
      body: new URLSearchParams(new FormData(form))
    });
    const result = await response.json();
    status.textContent = result.message;
    if (response.ok) form.reset();
  } catch {
    status.textContent = 'Your inquiry could not be sent. Please try again.';
  } finally {
    submit.disabled = false;
  }
});
