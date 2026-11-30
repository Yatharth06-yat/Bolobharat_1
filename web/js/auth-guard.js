/**
 * BoloBharat - Authentication Guard & Session Manager
 * Ensures users are authenticated before accessing protected pages.
 * Enforces role-based access for Admin vs Customer.
 */

(function() {
  const currentPath = window.location.pathname;

  // Do not guard login page
  if (currentPath === '/login' || currentPath.endsWith('login.html')) {
    return;
  }

  try {
    const raw = localStorage.getItem('arthiq_user');
    const user = raw ? JSON.parse(raw) : null;

    if (!user || !user.id) {
      // Not logged in -> redirect to login page immediately
      window.location.replace('/login');
      return;
    }

    // Role check for Admin portal
    if (currentPath === '/admin' || currentPath.endsWith('admin.html')) {
      if (user.role !== 'admin') {
        alert('Access Denied: Admin privileges required.');
        window.location.replace('/');
        return;
      }
    }
  } catch (err) {
    console.error('Auth verification error:', err);
    window.location.replace('/login');
  }
})();

// Global Logout function
function logout() {
  localStorage.removeItem('arthiq_user');
  window.location.href = '/login';
}

// Global helper to get current logged-in user
function getCurrentUser() {
  try {
    return JSON.parse(localStorage.getItem('arthiq_user') || 'null');
  } catch (e) {
    return null;
  }
}

// Populate user info in UI once DOM is loaded
document.addEventListener('DOMContentLoaded', () => {
  const user = getCurrentUser();
  if (!user) return;

  // Update user name in top header or sidebar if present
  document.querySelectorAll('.current-user-name').forEach(el => {
    el.textContent = user.name || 'User';
  });

  document.querySelectorAll('.current-user-email').forEach(el => {
    el.textContent = user.email || '';
  });

  document.querySelectorAll('.current-user-role').forEach(el => {
    el.textContent = (user.role || 'user').toUpperCase();
  });
});
