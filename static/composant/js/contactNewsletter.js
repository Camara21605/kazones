
  (function () {
    const form = document.getElementById('contactForm');
    const alertBox = document.getElementById('formAlert');
    const submitBtn = document.getElementById('submitBtn');

    if (!form || !alertBox || !submitBtn) {
      return;
    }

    form.addEventListener('submit', function (e) {
      e.preventDefault();

      if (!form.checkValidity()) {
        form.classList.add('was-validated');
        return;
      }

      submitBtn.disabled = true;
      submitBtn.querySelector('.btn-text').textContent = 'Envoi en cours...';
      submitBtn.querySelector('.btn-spinner').classList.remove('d-none');

      const formData = new FormData(form);

      fetch(form.action, {
        method: 'POST',
        body: formData,
        headers: {
          'X-CSRFToken': form.querySelector('[name=csrfmiddlewaretoken]').value
        }
      })
        .then(function (response) {
          return response.text();
        })
        .then(function () {
          submitBtn.disabled = false;
          submitBtn.querySelector('.btn-text').textContent = 'Envoyer le message';
          submitBtn.querySelector('.btn-spinner').classList.add('d-none');

          form.reset();
          alertBox.className = 'alert alert-success mt-3';
          alertBox.textContent = 'Message envoye avec succes';
        })
        .catch(function () {
          submitBtn.disabled = false;
          submitBtn.querySelector('.btn-text').textContent = 'Envoyer le message';
          submitBtn.querySelector('.btn-spinner').classList.add('d-none');

          alertBox.className = 'alert alert-danger mt-3';
          alertBox.textContent = "Erreur lors de l'envoi";
        });
    });
  })();

  //La partie de Newsletter
  document.getElementById('newsletterForm')?.addEventListener('submit', async function (e) {
    e.preventDefault();

    const form = e.currentTarget;
    const mail = form.querySelector('[name="email"]');
    const feedback = document.getElementById('newsletterFeedback');
    const submitBtn = document.getElementById('newsletterSubmitBtn') || form.querySelector('button[type="submit"]');
    const submitText = submitBtn?.querySelector('.btn-text');
    const submitSpinner = submitBtn?.querySelector('.btn-spinner');
    const csrfToken = form.querySelector('[name=csrfmiddlewaretoken]')?.value;

    if (!mail || !feedback || !submitBtn || !csrfToken) {
      return;
    }

    if (!mail.checkValidity()) {
      mail.classList.add('is-invalid');
      feedback.className = 'alert alert-danger mb-0';
      feedback.textContent = 'Veuillez saisir une adresse email valide.';
      return;
    }

    mail.classList.remove('is-invalid');
    submitBtn.disabled = true;

    if (submitText) {
      submitText.textContent = 'Abonnement...';
    }
    submitSpinner?.classList.remove('d-none');
    feedback.className = 'alert d-none mb-0';
    feedback.textContent = '';

    try {
      const response = await fetch(form.action, {
        method: 'POST',
        body: new FormData(form),
        headers: {
          'X-CSRFToken': csrfToken,
          'Accept': 'application/json'
        }
      });

      const data = await response.json().catch(function () {
        return {
          ok: false,
          message: "Une erreur est survenue pendant l'abonnement."
        };
      });

      if (!response.ok || !data.ok) {
        feedback.className = 'alert alert-danger mb-0';
        feedback.textContent = data.message || "Une erreur est survenue pendant l'abonnement.";
        return;
      }

      feedback.className = data.created ? 'alert alert-success mb-0' : 'alert alert-info mb-0';
      feedback.textContent = data.message;

      if (data.created) {
        form.reset();
      }
    } catch (error) {
      feedback.className = 'alert alert-danger mb-0';
      feedback.textContent = "Impossible d'enregistrer votre abonnement pour le moment.";
    } finally {
      submitBtn.disabled = false;

      if (submitText) {
        submitText.textContent = "S'abonner";
      }
      submitSpinner?.classList.add('d-none');
    }
  });