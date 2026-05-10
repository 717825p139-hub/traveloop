// Auto-dismiss alerts after 4 seconds
document.querySelectorAll('.alert').forEach(el => {
  setTimeout(() => el.style.display = 'none', 4000);
});

// City search widget (used in trip detail add-stop form)
const cityInput = document.getElementById('stop-city');
if (cityInput) {
  let timeout;
  cityInput.addEventListener('input', () => {
    clearTimeout(timeout);
    const q = cityInput.value.trim();
    if (q.length < 2) return hideSuggestions();
    timeout = setTimeout(() => fetchCities(q), 250);
  });
  document.addEventListener('click', hideSuggestions);
}

function fetchCities(q) {
  fetch(`/api/cities/search?q=${encodeURIComponent(q)}`)
    .then(r => r.json())
    .then(cities => {
      let box = document.getElementById('city-suggestions');
      if (!box) {
        box = document.createElement('ul');
        box.id = 'city-suggestions';
        box.style.cssText = 'position:absolute;background:#fff;border:1px solid #e4e2da;border-radius:8px;list-style:none;padding:4px 0;z-index:200;min-width:200px;';
        cityInput.parentNode.style.position = 'relative';
        cityInput.parentNode.appendChild(box);
      }
      box.innerHTML = '';
      cities.slice(0, 6).forEach(c => {
        const li = document.createElement('li');
        li.textContent = `${c.name}, ${c.country}`;
        li.style.cssText = 'padding:8px 14px;cursor:pointer;font-size:13px;';
        li.addEventListener('mouseenter', () => li.style.background = '#f5f4f0');
        li.addEventListener('mouseleave', () => li.style.background = '');
        li.addEventListener('mousedown', () => {
          cityInput.value = c.name;
          const countryInput = document.getElementById('stop-country');
          if (countryInput) countryInput.value = c.country;
          hideSuggestions();
        });
        box.appendChild(li);
      });
    });
}

function hideSuggestions() {
  const box = document.getElementById('city-suggestions');
  if (box) box.remove();
}
