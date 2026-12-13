import {destinations} from './destinations.js';

// Use the plan on screen, even during momentary comparisons. Preserve which lists
// a student opened when the plan changes. Clear all state for partial journeys.
export function showDestinations(plan, escape) {
  const section = document.querySelector('#destinations');
  if (!plan) {
    section.replaceChildren();
    section.hidden = true;
    delete section.dataset.schedule;
    return;
  }
  const key = plan.flat().join();
  if (section.dataset.schedule === key) return;
  const {heading, programmes, employers} = destinations(plan);
  function group(id, title, entries) {
    if (!entries.length) return '';
    const open = section.querySelector('#' + id)?.open;
    return `<details id="${id}" ${open ? 'open' : ''}>
      <summary>${title}<span>${entries.length}</span></summary>
      <ul>${entries.map(entry => '<li>' + entry + '</li>').join('')}</ul></details>`;
  }
  section.innerHTML = `<h2 id="dest-title">Where could this degree take you?</h2>
    ${programmes.length || employers.length
      ? `<p>These are examples from UCR alumni who studied related subjects. Their courses varied. These examples cannot predict admission or employment.</p>
         <div class="outcomes">
           ${group('programmes', heading, programmes.map(([name, institution]) => `<strong>${escape(name)}</strong> · ${escape(institution)}`))}
           ${group('employers', 'Employers', employers.map(escape))}
         </div>`
      : '<p>We have too few closely related alumni examples to show for this plan. This says nothing about your eligibility for further study or work.</p>'}`;
  section.dataset.schedule = key;
  section.hidden = false;
}
