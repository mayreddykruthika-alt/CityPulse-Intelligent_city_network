# Windows rehearsal checklist (not yet performed)

Do this several days before the presentation, with internet access for the installs.

1. Install Packet Tracer 9.0.1, Python 3.12 and Node.js (20 or newer).
2. Copy `CityPulse-for-Windows.zip` to the laptop and unzip it.
3. Follow "Setup on Windows" and "Connect Packet Tracer" in the README.
4. Type the controller username and password into `backend\.env` (it is not in the zip).
5. Run the backend and dashboard. The top bar must say "Packet Tracer: Connected".
6. Check: 15 devices online; one path trace reaches; one link failure, recovery and restore.

Things to watch (unknown until tried):
- whether the controller setting and account are still there after opening the .pkt;
- whether Windows Firewall asks about Python, Node or Packet Tracer;
- whether the newest library versions install cleanly.
