const dateFormatter = new Intl.DateTimeFormat("es-BO", { dateStyle: "medium" });
const dateTimeFormatter = new Intl.DateTimeFormat("es-BO", { dateStyle: "short", timeStyle: "medium" });
const numberFormatter = new Intl.NumberFormat("es-BO");

export const formatDate = (iso) => (iso ? dateFormatter.format(new Date(iso)) : "—");
export const formatDateTime = (iso) => (iso ? dateTimeFormatter.format(new Date(iso)) : "—");
export const formatNumber = (n) => (n == null ? "—" : numberFormatter.format(n));
