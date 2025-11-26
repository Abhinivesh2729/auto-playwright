document.addEventListener('DOMContentLoaded', () => {
  // Page Loader
  const loader = document.getElementById('page-loader');
  if (loader) {
    setTimeout(() => {
      loader.style.opacity = '0';
      setTimeout(() => {
        loader.style.display = 'none';
      }, 500);
    }, 800); // Simulate loading time
  }

  // Button Loading State
  const buttons = document.querySelectorAll('.btn-loading');
  buttons.forEach(btn => {
    btn.addEventListener('click', function(e) {
      if (this.getAttribute('type') === 'submit') return; // Let form handle it if submit
      
      const originalText = this.innerHTML;
      this.innerHTML = '<div class="spinner" style="width:20px;height:20px;border-width:2px;"></div>';
      this.style.pointerEvents = 'none';
      
      setTimeout(() => {
        this.innerHTML = originalText;
        this.style.pointerEvents = 'auto';
      }, 2000);
    });
  });

  // Active Link Highlighting
  const currentPath = window.location.pathname.split('/').pop();
  const navLinks = document.querySelectorAll('.nav-link');
  navLinks.forEach(link => {
    if (link.getAttribute('href') === currentPath) {
      link.classList.add('active');
    }
  });
});
