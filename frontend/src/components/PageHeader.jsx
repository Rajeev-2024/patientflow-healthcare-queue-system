import "./PageHeader.css";


function PageHeader({ title, subtitle, children }) {
  const today = new Date().toLocaleDateString("en-IN", {
    weekday: "long",
    day: "numeric",
    month: "long",
    year: "numeric",
  });

  return (
    <div className="page-header">
      <div>
        <h1>{title}</h1>
        {subtitle && <p>{subtitle}</p>}
      </div>
      <div className="page-header-right">
        {children}
        <span className="date-chip">📅 {today}</span>
      </div>
    </div>
  );
}

export default PageHeader;