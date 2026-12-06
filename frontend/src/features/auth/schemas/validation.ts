/**
 * Pure client-side validation functions mirroring backend Pydantic rules.
 *
 * Exports:
 * - validateEmail, validateFullName, validatePassword, validateConfirmPassword
 * - validateLoginForm, validateRegisterForm
 */

const EMAIL_REGEX = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;

/**
 * Validate an email address.
 * @param email Email string.
 * @returns Error message or undefined if valid.
 */
export function validateEmail(email: string): string | undefined {
  const trimmed = email.trim();
  if (!trimmed) return "Email is required";
  if (!EMAIL_REGEX.test(trimmed)) return "Enter a valid email address";
  return undefined;
}

/**
 * Validate a user's full name (2 to 150 characters).
 * @param fullName Full name string.
 * @returns Error message or undefined if valid.
 */
export function validateFullName(fullName: string): string | undefined {
  const trimmed = fullName.trim();
  if (!trimmed) return "Full name is required";
  if (trimmed.length < 2) return "Full name must be at least 2 characters";
  if (trimmed.length > 150) return "Full name must be at most 150 characters";
  return undefined;
}

/**
 * Validate a password (8 to 128 characters).
 * @param password Password string.
 * @returns Error message or undefined if valid.
 */
export function validatePassword(password: string): string | undefined {
  if (!password) return "Password is required";
  if (password.length < 8) return "Password must be at least 8 characters";
  if (password.length > 128) return "Password must be at most 128 characters";
  return undefined;
}

/**
 * Validate that password confirmation matches the password.
 * @param password Original password.
 * @param confirmPassword Confirmation password.
 * @returns Error message or undefined if matching.
 */
export function validateConfirmPassword(
  password: string,
  confirmPassword: string
): string | undefined {
  if (!confirmPassword) return "Please confirm your password";
  if (password !== confirmPassword) return "Passwords do not match";
  return undefined;
}

/**
 * Validate login form fields.
 * @param email Email input.
 * @param password Password input.
 * @returns Map of field names to error messages.
 */
export function validateLoginForm(
  email: string,
  password: string
): Record<string, string> {
  const errors: Record<string, string> = {};
  const emailErr = validateEmail(email);
  if (emailErr) errors.email = emailErr;
  if (!password) errors.password = "Password is required";
  return errors;
}

/**
 * Validate public registration form fields.
 * @param fullName Full name input.
 * @param email Email input.
 * @param password Password input.
 * @param confirmPassword Confirmation password input.
 * @returns Map of field names to error messages.
 */
export function validateRegisterForm(
  fullName: string,
  email: string,
  password: string,
  confirmPassword: string
): Record<string, string> {
  const errors: Record<string, string> = {};
  const nameErr = validateFullName(fullName);
  const emailErr = validateEmail(email);
  const passErr = validatePassword(password);
  const confirmErr = validateConfirmPassword(password, confirmPassword);

  if (nameErr) errors.full_name = nameErr;
  if (emailErr) errors.email = emailErr;
  if (passErr) errors.password = passErr;
  if (confirmErr) errors.confirm_password = confirmErr;

  return errors;
}
