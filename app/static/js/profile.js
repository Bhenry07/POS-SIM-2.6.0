/**
 * Profile Page JavaScript
 * Handles user profile management, password changes, and activity display
 */

// Global state
let originalProfile = {};
let profileData = {};

// ============================================================================
// Initialization
// ============================================================================

document.addEventListener("DOMContentLoaded", function () {
  loadProfilePageData();
  loadRecentActivity();
  setupEventListeners();
});

// ============================================================================
// Setup Event Listeners
// ============================================================================

function setupEventListeners() {
  // Profile form changes
  document
    .getElementById("email")
    .addEventListener("input", handleProfileChange);
  document
    .getElementById("fullName")
    .addEventListener("input", handleProfileChange);

  // Profile buttons
  document
    .getElementById("saveProfileBtn")
    .addEventListener("click", saveProfile);
  document
    .getElementById("cancelProfileBtn")
    .addEventListener("click", cancelProfileChanges);

  // Password form changes
  document
    .getElementById("currentPassword")
    .addEventListener("input", handlePasswordChange);
  document.getElementById("newPassword").addEventListener("input", function () {
    checkPasswordStrength(this.value);
    handlePasswordChange();
  });
  document
    .getElementById("confirmPassword")
    .addEventListener("input", handlePasswordChange);

  // Password buttons
  document
    .getElementById("changePasswordBtn")
    .addEventListener("click", changePassword);
  document
    .getElementById("cancelPasswordBtn")
    .addEventListener("click", cancelPasswordChanges);

  // Password toggle buttons
  document.querySelectorAll(".password-toggle").forEach((btn) => {
    btn.addEventListener("click", function () {
      const targetId = this.getAttribute("data-target");
      const input = document.getElementById(targetId);
      const icon = this.querySelector("i");

      if (input.type === "password") {
        input.type = "text";
        icon.classList.remove("bi-eye");
        icon.classList.add("bi-eye-slash");
      } else {
        input.type = "password";
        icon.classList.remove("bi-eye-slash");
        icon.classList.add("bi-eye");
      }
    });
  });
}

// ============================================================================
// Profile Management
// ============================================================================

async function loadProfilePageData() {
  try {
    const response = await fetch("/api/users/me/profile");

    if (!response.ok) {
      throw new Error("Failed to load profile");
    }

    profileData = await response.json();
    originalProfile = JSON.parse(JSON.stringify(profileData)); // Deep copy

    // Update profile header
    const displayName = profileData.full_name || profileData.username;
    document.getElementById("profileDisplayName").textContent = displayName;
    document.getElementById("profileRole").textContent =
      profileData.profile_name || "No Profile";

    // Update status
    const statusEl = document.getElementById("profileStatus");
    if (profileData.is_locked) {
      statusEl.className = "profile-status locked";
      statusEl.innerHTML = '<i class="bi bi-lock-fill"></i> Locked';
    } else if (!profileData.is_active) {
      statusEl.className = "profile-status";
      statusEl.innerHTML = '<i class="bi bi-x-circle-fill"></i> Inactive';
    } else {
      statusEl.className = "profile-status active";
      statusEl.innerHTML = '<i class="bi bi-check-circle-fill"></i> Active';
    }

    // Populate form fields
    document.getElementById("username").value = profileData.username;
    document.getElementById("email").value = profileData.email || "";
    document.getElementById("fullName").value = profileData.full_name || "";
    document.getElementById("profileName").value =
      profileData.profile_name || "No Profile";

    // Format dates
    document.getElementById("createdAt").value = formatDate(
      profileData.created_at
    );
    document.getElementById("lastLogin").value = profileData.last_login
      ? formatRelativeTime(profileData.last_login)
      : "Never";
  } catch (error) {
    console.error("Error loading profile:", error);
    showToast("Error", "Failed to load profile information", "danger");
  }
}

function handleProfileChange() {
  const email = document.getElementById("email").value.trim();
  const fullName = document.getElementById("fullName").value.trim();

  const hasChanges =
    email !== (originalProfile.email || "") ||
    fullName !== (originalProfile.full_name || "");

  document.getElementById("saveProfileBtn").disabled = !hasChanges;
}

async function saveProfile() {
  const email = document.getElementById("email").value.trim();
  const fullName = document.getElementById("fullName").value.trim();

  // Validate email
  if (email && !isValidEmail(email)) {
    showToast(
      "Validation Error",
      "Please enter a valid email address",
      "danger"
    );
    return;
  }

  const saveBtn = document.getElementById("saveProfileBtn");
  saveBtn.disabled = true;
  saveBtn.innerHTML = '<i class="bi bi-hourglass-split"></i> Saving...';

  try {
    const response = await fetch("/api/users/me/profile", {
      method: "PUT",
      headers: {
        "Content-Type": "application/json",
      },
      body: JSON.stringify({
        email: email || null,
        full_name: fullName || null,
      }),
    });

    const data = await response.json();

    if (!response.ok) {
      throw new Error(data.detail || "Failed to update profile");
    }

    showToast(
      "Success",
      data.message || "Profile updated successfully",
      "success"
    );

    // Reload profile to get fresh data
    await loadProfilePageData();

    // Update global navigation dropdown if username changed
    if (typeof loadUserProfile === "function") {
      loadUserProfile();
    }
  } catch (error) {
    console.error("Error updating profile:", error);
    showToast("Error", error.message || "Failed to update profile", "danger");
  } finally {
    saveBtn.disabled = false;
    saveBtn.innerHTML = '<i class="bi bi-save"></i> Save Changes';
  }
}

function cancelProfileChanges() {
  document.getElementById("email").value = originalProfile.email || "";
  document.getElementById("fullName").value = originalProfile.full_name || "";
  document.getElementById("saveProfileBtn").disabled = true;
}

// ============================================================================
// Password Management
// ============================================================================

function handlePasswordChange() {
  const current = document.getElementById("currentPassword").value;
  const newPass = document.getElementById("newPassword").value;
  const confirm = document.getElementById("confirmPassword").value;

  const isValid =
    current.length > 0 &&
    newPass.length >= 8 &&
    confirm.length > 0 &&
    newPass === confirm &&
    checkPasswordRequirements(newPass);

  document.getElementById("changePasswordBtn").disabled = !isValid;
}

function checkPasswordStrength(password) {
  const strengthIndicator = document.getElementById("passwordStrength");
  const strengthBar = document.getElementById("strengthBar");
  const strengthText = document.getElementById("strengthText");

  if (!password || password.length === 0) {
    strengthIndicator.style.display = "none";
    return;
  }

  strengthIndicator.style.display = "block";

  const requirements = checkPasswordRequirements(password);
  const metCount = Object.values(requirements).filter(Boolean).length;

  // Update strength bar
  strengthBar.className = "strength-bar-fill";
  strengthText.className = "strength-text";

  if (metCount <= 2) {
    strengthBar.classList.add("weak");
    strengthText.classList.add("weak");
    strengthText.textContent = "Weak";
  } else if (metCount <= 4) {
    strengthBar.classList.add("medium");
    strengthText.classList.add("medium");
    strengthText.textContent = "Medium";
  } else {
    strengthBar.classList.add("strong");
    strengthText.classList.add("strong");
    strengthText.textContent = "Strong";
  }

  // Update individual requirements
  updateRequirement("req-length", requirements.length);
  updateRequirement("req-uppercase", requirements.uppercase);
  updateRequirement("req-lowercase", requirements.lowercase);
  updateRequirement("req-number", requirements.number);
  updateRequirement("req-special", requirements.special);
}

function checkPasswordRequirements(password) {
  return {
    length: password.length >= 8,
    uppercase: /[A-Z]/.test(password),
    lowercase: /[a-z]/.test(password),
    number: /\d/.test(password),
    special: /[!@#$%^&*(),.?":{}|<>_\-+=\[\]\\;/`~]/.test(password),
  };
}

function updateRequirement(elementId, isMet) {
  const el = document.getElementById(elementId);
  const icon = el.querySelector("i");

  if (isMet) {
    el.classList.add("met");
    icon.className = "bi bi-check-circle-fill";
  } else {
    el.classList.remove("met");
    icon.className = "bi bi-x-circle";
  }
}

async function changePassword() {
  const current = document.getElementById("currentPassword").value;
  const newPass = document.getElementById("newPassword").value;
  const confirm = document.getElementById("confirmPassword").value;

  // Validate passwords match
  if (newPass !== confirm) {
    showToast("Validation Error", "Passwords do not match", "danger");
    return;
  }

  // Validate requirements
  const requirements = checkPasswordRequirements(newPass);
  if (!Object.values(requirements).every(Boolean)) {
    showToast(
      "Validation Error",
      "Password does not meet all requirements",
      "danger"
    );
    return;
  }

  const changeBtn = document.getElementById("changePasswordBtn");
  changeBtn.disabled = true;
  changeBtn.innerHTML = '<i class="bi bi-hourglass-split"></i> Changing...';

  try {
    const response = await fetch("/api/users/me/password", {
      method: "PUT",
      headers: {
        "Content-Type": "application/json",
      },
      body: JSON.stringify({
        current_password: current,
        new_password: newPass,
        confirm_password: confirm,
      }),
    });

    const data = await response.json();

    if (!response.ok) {
      // Handle validation errors
      if (
        data.detail &&
        typeof data.detail === "object" &&
        data.detail.errors
      ) {
        const errorMessage = data.detail.errors.join("<br>");
        showToast("Validation Error", errorMessage, "danger");
      } else {
        throw new Error(data.detail || "Failed to change password");
      }
      return;
    }

    showToast(
      "Success",
      data.message || "Password changed successfully",
      "success"
    );

    // Clear form
    cancelPasswordChanges();
  } catch (error) {
    console.error("Error changing password:", error);
    showToast("Error", error.message || "Failed to change password", "danger");
  } finally {
    changeBtn.disabled = false;
    changeBtn.innerHTML = '<i class="bi bi-shield-check"></i> Change Password';
  }
}

function cancelPasswordChanges() {
  document.getElementById("currentPassword").value = "";
  document.getElementById("newPassword").value = "";
  document.getElementById("confirmPassword").value = "";
  document.getElementById("passwordStrength").style.display = "none";
  document.getElementById("changePasswordBtn").disabled = true;

  // Reset requirements
  const requirements = [
    "length",
    "uppercase",
    "lowercase",
    "number",
    "special",
  ];
  requirements.forEach((req) => updateRequirement(`req-${req}`, false));
}

// ============================================================================
// Activity Management
// ============================================================================

async function loadRecentActivity() {
  try {
    const response = await fetch("/api/users/me/activity?limit=10");

    if (!response.ok) {
      throw new Error("Failed to load activity");
    }

    const data = await response.json();
    renderActivity(data.activity);
  } catch (error) {
    console.error("Error loading activity:", error);
    document.getElementById("activityList").innerHTML = `
      <li class="empty-state">
        <i class="bi bi-exclamation-triangle"></i>
        <p>Failed to load activity</p>
      </li>
    `;
  }
}

function renderActivity(activities) {
  const listEl = document.getElementById("activityList");

  if (!activities || activities.length === 0) {
    listEl.innerHTML = `
      <li class="empty-state">
        <i class="bi bi-inbox"></i>
        <p>No recent activity</p>
      </li>
    `;
    return;
  }

  const html = activities
    .map((activity) => {
      const actionType = getActionType(activity.action);
      const actionText = formatActionText(activity);

      return `
      <li class="activity-item ${actionType}">
        <div class="activity-action">${actionText}</div>
        ${
          activity.resource_type
            ? `<div class="activity-details">
            ${activity.resource_type}: ${activity.resource_id || "N/A"}
          </div>`
            : ""
        }
        <div class="activity-time">
          <i class="bi bi-clock"></i> ${formatRelativeTime(activity.timestamp)}
        </div>
      </li>
    `;
    })
    .join("");

  listEl.innerHTML = html;
}

function getActionType(action) {
  const actionLower = action.toLowerCase();
  if (actionLower.includes("create")) return "create";
  if (actionLower.includes("delete")) return "delete";
  if (actionLower.includes("update") || actionLower.includes("modify"))
    return "update";
  return "access";
}

function formatActionText(activity) {
  const action = activity.action.replace(/_/g, " ");
  return action.charAt(0).toUpperCase() + action.slice(1);
}

// ============================================================================
// Utility Functions
// ============================================================================

function formatDate(dateString) {
  const date = new Date(dateString);
  return date.toLocaleDateString("en-US", {
    year: "numeric",
    month: "long",
    day: "numeric",
  });
}

function formatRelativeTime(timestamp) {
  const now = new Date();
  const past = new Date(timestamp);
  const diffMs = now - past;
  const diffSecs = Math.floor(diffMs / 1000);
  const diffMins = Math.floor(diffSecs / 60);
  const diffHours = Math.floor(diffMins / 60);
  const diffDays = Math.floor(diffHours / 24);

  if (diffSecs < 60) return "just now";
  if (diffMins < 60) return `${diffMins} minute${diffMins > 1 ? "s" : ""} ago`;
  if (diffHours < 24) return `${diffHours} hour${diffHours > 1 ? "s" : ""} ago`;
  if (diffDays < 7) return `${diffDays} day${diffDays > 1 ? "s" : ""} ago`;

  // Format as date for older entries
  return past.toLocaleDateString("en-US", {
    month: "short",
    day: "numeric",
    year: "numeric",
  });
}

function isValidEmail(email) {
  const emailRegex = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;
  return emailRegex.test(email);
}

function showToast(title, message, type = "info") {
  // Use existing toast system from dashboard or create new one
  if (typeof window.showToast === "function") {
    window.showToast(message, type, title);
  } else {
    // Fallback to alert if toast system not available
    alert(`${title}: ${message}`);
  }
}
