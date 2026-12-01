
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

      <p className="menu-label">MAIN MENU</p>

      <nav>
        {navigation.map((item) => {
          const Icon = item.icon;

          return (
            <button
              key={item.name}
              className={`nav-item ${activePage === item.name ? "active" : ""}`}
              onClick={() => setActivePage(item.name)}
            >
              <Icon size={19} />
              <span>{item.name}</span>
            </button>
          );
        })}
      </nav>

      <div className="sidebar-footer">
        <span className="online-dot"></span>
        Network monitoring system
        <small>CityPulse v1.0</small>
      </div>
    </aside>
  );
}
