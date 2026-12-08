/** tone: neutral | green | olive | blue | amber | red | purple */
export function Badge({ tone = "neutral", children }) {
  return <span className={`ui-badge ui-badge--${tone}`}>{children}</span>;
}
