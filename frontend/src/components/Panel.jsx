export default function Panel({ title, subtitle, actions, children }) {
  return (
    <section className="card panel">
      <div className="panel-header">
        <div>
          <h2>{title}</h2>
          {subtitle ? <p>{subtitle}</p> : null}
        </div>
        {actions ? <div className="panel-actions">{actions}</div> : null}
      </div>
      <div>{children}</div>
    </section>
  );
}
