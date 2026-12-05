# Raitile

Welcome to the official Raitile App Store GitHub repository!

## What is Raitile and what is our goal?

Raitile is an ecosystem of independent programs designed to simplify game development and distribution while giving developers more freedom and control.

The ecosystem consists of:
- **Raitile [Name TBD]:** A tool that simplifies transferring assets between programs.
- **Raitile [Name TBD]:** A lightweight launcher that brings everything together in one place.
- **Raitile Shop:** An open-source application store that lets developers publish and update their games, choose how much of their net revenue they want to share with Raitile (with a minimum commission of 2%), and change that percentage whenever they want.

**Each program can be used independently.** All of this is meant to let developers focus on just one thing: building their projects.

## Why "Raitile"?

When I was trying to come up with a name for the project, I looked out my window. It was raining, and I saw some roof tiles.
Imagine this with me: raindrops are applications, and the gutter is the user. What do you need to bring the water to the gutter? Roof tiles!
Remove the "n" from "rain tile" to make it sound cleaner, and **Raitile** is born!

## Why did I decide to create Raitile?

I started thinking about developers and realized that many existing app stores could do much more to support the creators whose work attracts users and generates sales. I thought it would be great if an app store finally dared to make that kind of "mistake."

## How can I contribute?

There are many ways to contribute to Raitile:
- **Give feedback:** Tell us how we can improve existing features or suggest new ideas.
- **Make a donation (coming later):** Help keep Raitile's servers running.
- **Star and share the project:** Star and share the repository on GitHub if you believe in our vision.
- **Create your own version:** Fork and modify Raitile in accordance with the GNU General Public License v3.0 (GPLv3).
- **Switch to Raitile (coming later):** Start using and publishing with Raitile products.
- **Simply appreciate our work:** Every bit of support counts!

For more info see:

`Raitile/CONTRIBUTING.md`

## Project Status and Development Philosophy

Raitile is currently in its early planning and development stage. No functional product has been released yet, but the project is actively being built.

We aim to prioritize meaningful updates over frequent releases. Security fixes, critical optimizations, and highly requested quality-of-life improvements take priority over minor changes that bring little noticeable value.

**The project is evolving gradually, with community feedback helping shape its direction.**

## License

A software license is a legal document that defines how you can use, modify, and distribute someone else's work.
Raitile is licensed under the **GNU General Public License v3.0 (GPLv3)**.

Thanks for supporting us!

---

## Technical Documentation

### Server Discovery DNS Configuration

Before starting server discovery, configure the DNS peer's IPv4 address in `Shop/Server/database/dns_server.json`:

```json
{
    "dns": "x.x.x.x"
}
```
Note: Because Raitile is not yet in its deployment phase, an example IP address is currently used.

Metadata Exchange

The discovery listener exchanges the known_users.json, known_servers.json, and known_games.json registries with trusted servers over mutual TLS (mTLS). New entries are merged automatically; however, if the same ID has conflicting values across two servers, the sync is rejected and neither copy is overwritten.

Before a server can synchronize, its certificate name must already be listed in the receiving server's known_servers.json. User certificates can register their own user identity, but user clients cannot synchronize or retrieve the server and user registries.

Game entries use the game ID as the JSON key and include a display name and a hosting server name. When a client retrieves the catalogue, the server dynamically adds its current IPv4 address as server_ip so the client can reach the host:
JSON
```json
{
    "game-id-123": {
        "name": "Example game",
        "server": "shop-server-1"
    }
}
```
An authenticated, registered user can retrieve the game catalogue via Shop/Server/Scripts/Metadata_Exchange.py. The Go supervisor can invoke it and read the returned JSON from stdout, or use --output to save a local copy. Run the following command from the Shop directory (catalog registers the user's own certificate identity before requesting the catalogue):
Bash
```bash
python -m Server.Scripts.Metadata_Exchange catalog \
  --server-name shop-server-1 \
  --server-ip 192.0.2.10 \
  --user-name alice \
  --certificate /path/to/user.crt \
  --private-key /path/to/user.key \
  --output /path/to/known_games.json
```

    Scope: This exchange is strictly limited to metadata; it does not transfer game files or process purchases. Users can retrieve the catalogue, but they cannot modify server or game registries.
