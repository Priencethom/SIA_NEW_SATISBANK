(function () {
'use strict';
window.initializeBankingQuestionnaire = function(root=document) {
const wizard = root.querySelector('#survey-form');
if (wizard && !wizard.dataset.wizardReady) {
    wizard.dataset.wizardReady='true';
    const steps = [...wizard.querySelectorAll('[data-step]')];
    const next = wizard.querySelector('#next');
    const previous = wizard.querySelector('#previous');
    const submit = wizard.querySelector('#submit-preferences');
    const error = wizard.querySelector('#wizard-error');
    const stepLabel = wizard.querySelector('#step-label');
    const banks = wizard.querySelector('#current-banks');
    const search = wizard.querySelector('#bank-search');
    const titles = ['Banking Profile', 'Banking Needs', 'Banking Priorities', 'Bank Accessibility'];
    const groups = [['client_type', 'current_banks'], ['services', 'preferences'],
                    ['service_quality', 'trust_security', 'digital_banking'], ['accessibility']];
    let step = 0;

    function checked(name) {
        return [...wizard.querySelectorAll('input[name="' + name + '"]:checked:not(:disabled)')];
    }

    function filterBanks() {
        const term = search.value.trim().toLowerCase();
        banks.querySelectorAll('[data-bank]').forEach(label => {
            label.hidden = !label.dataset.bank.includes(term);
        });
    }

    function syncFields() {
        const existing = checked('client_type')[0]?.value === 'existing';
        banks.hidden = !existing;
        banks.disabled = !existing;
        if (!existing) {
            banks.querySelectorAll('input[type="checkbox"]').forEach(input => { input.checked = false; });
            search.value = '';
            filterBanks();
        }
        for (const [name, field] of [['current_banks','other_bank'], ['services','other_service']]) {
            const input = wizard.elements[field];
            const active = checked(name).some(choice => choice.value === 'Other');
            input.closest('.manual').hidden = !active;
            input.disabled = !active;
            if (!active) input.value = '';
        }
    }

    function review() {
        wizard.querySelectorAll('[data-review]').forEach(output => {
            const name = output.dataset.review;
            const values = checked(name).map(input => {
                if (input.value === 'Other') {
                    const field = name === 'current_banks' ? 'other_bank' : 'other_service';
                    return 'Other \u2014 ' + wizard.elements[field].value.trim();
                }
                return [...input.labels[0].querySelectorAll('span')].map(span => span.textContent.trim()).join(' \u2014 ');
            });
            output.textContent = values.join(', ') || 'No current selection';
        });
    }

    function problem(index) {
        for (const name of groups[index]) {
            if (name === 'current_banks' && banks.disabled) continue;
            if (!checked(name).length && !wizard.querySelector('[data-legacy="' + name + '"]')) {
                return 'Please answer each question in this step.';
            }
        }
        for (const field of steps[index].querySelectorAll('.manual input:not(:disabled)')) {
            if (!field.value.trim() || field.value.trim().length > 120) {
                return 'Enter a name of 1 to 120 characters for Other.';
            }
        }
        return '';
    }

    function show(focus = false) {
        steps.forEach((section, index) => { section.hidden = index !== step; });
        wizard.querySelector('#survey-progress').value = step + 1;
        stepLabel.textContent = 'Step ' + (step + 1) + ' of 4 \u00b7 ' + titles[step];
        previous.hidden = step === 0;
        next.hidden = step === 3;
        submit.hidden = step !== 3;
        error.hidden = true;
        review();
        if (focus) stepLabel.focus();
    }

    function showError(message) {
        error.textContent = message;
        error.hidden = false;
        error.scrollIntoView({block:'nearest'});
    }

    next.addEventListener('click', () => {
        const message = problem(step);
        if (message) return showError(message);
        step++;
        show(true);
    });
    previous.addEventListener('click', () => { step--; show(true); });
    search.addEventListener('input', filterBanks);
    wizard.addEventListener('input', review);
    wizard.addEventListener('change', event => {
        const input = event.target;
        const exclusive = {services:'Not sure yet', accessibility:'No specific preference'}[input.name];
        if (exclusive && input.checked) {
            checked(input.name).forEach(other => {
                if (other !== input && (other.value === exclusive || input.value === exclusive)) other.checked = false;
            });
        }
        syncFields();
        review();
    });
    wizard.addEventListener('submit', event => {
        const invalid = steps.findIndex((_, index) => problem(index));
        if (invalid !== -1 || step !== 3) {
            event.preventDefault();
            step = invalid === -1 ? Math.min(step + 1, 3) : invalid;
            show(true);
            if (invalid !== -1) showError(problem(step));
        }
    });
    wizard.querySelectorAll('[data-wizard-only]').forEach(element => { element.hidden = false; });
    wizard.elements.intent.value = 'save';
    submit.textContent = 'Save preferences';
    syncFields();
    if (wizard.querySelector('.alert.error')) step = Math.max(0, steps.findIndex((_, index) => problem(index)));
    show();
}

};
window.initializeBankingQuestionnaire();
})();
