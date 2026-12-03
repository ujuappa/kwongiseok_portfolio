// The optional character pick (docs/town-resume/plan.md → One view). A button
// in the square opens it; it never opens on its own and never blocks the town.
// Cancel or Escape closes it and returns focus to the button. The picked
// character stands in the square, and returning visitors see theirs at once.
import { getCharacter, setCharacter } from '../../lib/visitor';
import { VISITORS, type CharacterId } from '../../lib/characters';

const town = document.querySelector<HTMLElement>('[data-town]');
if (town) init(town);

function init(town: HTMLElement) {
  const $ = <T extends Element>(sel: string) => town.querySelector<T>(sel)!;
  const open = $<HTMLButtonElement>('[data-pick-open]');
  const form = $<HTMLFormElement>('[data-pick]');
  const confirm = $<HTMLButtonElement>('[data-pick-confirm]');
  const cancel = $<HTMLButtonElement>('[data-pick-cancel]');
  const radios = [...form.querySelectorAll<HTMLInputElement>('input[name="character"]')];
  const walkers = [...town.querySelectorAll<HTMLElement>('[data-walker]')];

  const isCharacter = (v: string | undefined): v is CharacterId => VISITORS.some((c) => c.id === v);

  const show = (id: CharacterId | null) => {
    for (const w of walkers) w.hidden = w.dataset.walker !== id;
    open.textContent = id ? 'Change character' : 'Pick a character for your visit';
  };

  const openPick = () => {
    const current = getCharacter();
    for (const r of radios) r.checked = r.value === current;
    confirm.disabled = !current;
    form.hidden = false;
    open.setAttribute('aria-expanded', 'true');
    (radios.find((r) => r.checked) ?? radios[0])?.focus();
  };

  const closePick = () => {
    form.hidden = true;
    open.setAttribute('aria-expanded', 'false');
    open.focus();
  };

  open.addEventListener('click', () => (form.hidden ? openPick() : closePick()));
  cancel.addEventListener('click', closePick);
  form.addEventListener('keydown', (e) => {
    if (e.key === 'Escape') {
      e.preventDefault();
      closePick();
    }
  });
  for (const radio of radios) radio.addEventListener('change', () => (confirm.disabled = false));

  form.addEventListener('submit', (e) => {
    e.preventDefault();
    const id = radios.find((r) => r.checked)?.value;
    if (!isCharacter(id)) return;
    setCharacter(id);
    show(id);
    closePick();
  });

  show(getCharacter());
  open.hidden = false;
}
