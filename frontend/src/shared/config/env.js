export const APP = import.meta.env.VITE_APP ?? "main";
export const IS_ADMIN = APP === "admin";
export const DJANGO_URL = import.meta.env.VITE_DJANGO_URL;
export const FLASK_URL = import.meta.env.VITE_FLASK_URL;