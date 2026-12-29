import { ConnectionPill } from "./ui";


export default function Navbar({ activePage }) {
  return (
    <header className="navbar">
      <div>
        <h2>{activePage}</h2>
        <p>Smart City Network Monitoring Platform</p>
      </div>

      <div className="navbar-right">
        <ConnectionPill />
        <div className="profile">CP</div>
      </div>
    </header>
  );
}
