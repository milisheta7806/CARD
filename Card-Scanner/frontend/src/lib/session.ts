// One place for everything the app keeps in the browser about sign-in.

const TOKEN_KEY = "card_scanner_token";
const USER_KEY = "card_scanner_user";
// Set once someone has signed up or in on this device, and kept after
// logout: decides whether the first screen is "create account" or "sign in".
const RETURNING_KEY = "card_scanner_has_account";

export interface SessionUser {
  id: string;
  email: string;
  full_name: string | null;
}

export function getToken(): string | null {
  if (typeof window === "undefined") return null;
  return localStorage.getItem(TOKEN_KEY);
}

export function saveSession(user: SessionUser, token: string) {
  localStorage.setItem(USER_KEY, JSON.stringify(user));
  localStorage.setItem(TOKEN_KEY, token);
  localStorage.setItem(RETURNING_KEY, "1");
}

export function clearSession() {
  localStorage.removeItem(USER_KEY);
  localStorage.removeItem(TOKEN_KEY);
  // Unsaved scans must not carry over to the next account.
  sessionStorage.removeItem("extractedCard");
  sessionStorage.removeItem("extractedCards");
}

export function hasAccountOnDevice(): boolean {
  return localStorage.getItem(RETURNING_KEY) === "1";
}
