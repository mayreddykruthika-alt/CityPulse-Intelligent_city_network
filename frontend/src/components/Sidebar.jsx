
export default function Sidebar({ navigation, activePage, setActivePage }) {
  return (
    <aside className="sidebar">
      <div className="brand">
        <div className="brand-icon">C</div>
        <div>
          <h2>CityPulse</h2>
          <span>Network Intelligence</span>
        </div>
      </div>

      {navigation.map((group) => (
        <div key={group.section}>
          <p className="menu-label">{group.section}</p>
          <nav>
            {group.items.map((item) => {
              const Icon = item.icon;

              return (
                <button
                  key={item.name}
                  title={item.name}
                  className={`nav-item ${activePage === item.name ? "active" : ""}`}
                  onClick={() => setActivePage(item.name)}
                >
                  <Icon size={17} />
                  <span>{item.name}</span>
                </button>
              );
            })}
          </nav>
        </div>
      ))}

      <div className="sidebar-footer">
        Network monitoring system
        <small>CityPulse v1.0</small>
      </div>
    </aside>
  );
}
