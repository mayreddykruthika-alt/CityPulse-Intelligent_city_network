
export default function Navbar({ activePage }) {
  return (
    <header className="navbar">
      <div>
        <h2>{activePage}</h2>
        <p>Smart City Network Monitoring Platform</p>
      </div>

      <div className="navbar-right">
        <span className="live-indicator">
          <span className="online-dot"></span>
          System Online
        </span>
        <div className="profile">CP</div>
      </div>
    </header>
  );
}
