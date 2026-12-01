/* Shared password controls work on authentication and private profile forms. */
(() => {
    document.querySelectorAll('[data-password]').forEach(button => button.addEventListener('click', () => {
        const input = document.getElementById(button.dataset.password);
        if (!input) return;
        const show = input.type === 'password';
        input.type = show ? 'text' : 'password';
        button.setAttribute('aria-pressed', String(show));
        button.setAttribute('aria-label', (show ? 'Hide ' : 'Show ') + (input.labels[0]?.textContent || 'password').trim().toLowerCase());
        const icon = button.querySelector('i');
        if (icon) icon.className = show ? 'ri-eye-off-line' : 'ri-eye-line';
    }));
    function feedback(password, confirmation, meter, output) {
        if (!password) return;
        const minimum = Math.max(8, password.minLength || 0);
        const value = password.value;
        if (confirmation) confirmation.setCustomValidity(confirmation.value && value !== confirmation.value ? 'Passwords must match.' : '');
        if (!meter) return;
        const predictable = /^(.)\1+$/u.test(value) || ['passwordpassword', '123456789012345', 'qwertyuiopasdfgh', 'letmeinletmeinletmein', '12345678901234567890'].includes(value.toLowerCase());
        const score = predictable ? 0 : value.length < minimum ? 1 : value.length < 20 ? 2 : value.length < 28 ? 3 : 4;
        meter.value = value ? score : 0;
        if (output) output.textContent = !value ? 'Use ' + minimum + ' to 256 characters. Choose a unique passphrase.' : predictable ? 'Choose a less predictable password or a unique passphrase.' : value.length < minimum ? 'Use at least ' + minimum + ' characters.' : ['','','Meets the length requirement. Use a unique passphrase.','Long passphrase. Avoid common phrases.','Long passphrase. Keep it unique.'][score];
    }
    const registration = document.getElementById('password');
    const change = document.getElementById('new_password');
    [registration, change].filter(Boolean).forEach(password => {
        const confirmation = document.getElementById(password.id === 'password' ? 'confirm_password' : 'confirm_new_password');
        const meter = document.querySelector('[data-strength-for="' + password.id + '"]') || document.getElementById('password-strength');
        const output = meter?.parentElement.querySelector('[data-strength-text]');
        const update = () => feedback(password, confirmation, meter, output);
        password.addEventListener('input', update);
        confirmation?.addEventListener('input', update);
        update();
    });
    const form = document.querySelector('[data-email-verification]');
    if (form) {
        const email = form.querySelector('[name="email"]');
        const password = form.querySelector('[name="current_password"]');
        const update = () => { password.required = email.value.trim().toLowerCase() !== form.dataset.emailVerification.toLowerCase(); };
        email.addEventListener('input', update);
        update();
    }
})();
document.querySelectorAll('form').forEach(form=>form.addEventListener('submit',event=>{if(event.defaultPrevented||!form.checkValidity())return;if(form.dataset.submitting){event.preventDefault();return;}form.dataset.submitting='true';form.setAttribute('aria-busy','true');form.querySelectorAll('[type="submit"]').forEach(button=>{button.disabled=true;button.textContent='Please wait...';});}));window.addEventListener('pageshow',()=>document.querySelectorAll('form').forEach(form=>{if(form.dataset.submitting){delete form.dataset.submitting;location.reload();}}));