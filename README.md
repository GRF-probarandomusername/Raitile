# Raitile


Hello and welcome to the official Raitile App Store GitHub repository!


## What is Raitile and what's our goal?

Raitile is an ecosystem of independent programs designed to simplify game development and distribution, while giving developers more freedom and control.
The programs are:
- Raitile ... (to name) a tool that simplifies transferring assets between programs.
- Raitile ... (to name) a lightweight launcher that brings everything together in one place.
- Raitile Shop an open-source application store that lets developers publish and update their games, choose how much of their net revenue they want to share with Raitile (with a minimum commission of 2%), and change that percentage whenever they want.
  
**Each program can be used independently.**

  All of this is meant to let developers focus on just one thing: building their projects.


## Why "Raitile"?

When I was trying to come up with a name for Raitile, I looked out of my window. It was raining, and I saw some roof tiles.
Imagine this with me: raindrops are applications, and the gutter is the user. What do you need to bring the water to the gutter? Roof tiles!
And that's it. Just remove the "n" to make it sound cleaner, and Raitile is born!


## Why did I decide to make Raitile?

I started thinking about developers and realized that many existing app stores could do much more to support the developers whose work attracts users and generates sales.
I thought it would be great if an app store finally dared to make that kind of "mistake".


## How can I contribute to Raitile?

There are many ways to contribute to Raitile:
- **Give feedback:**
Tell us how we can improve existing features, or suggest new ideas.
- **Make a donation (later in the project):**
Help keep Raitile's servers running.
- **Star and share the project:**
Star and share the project on GitHub if you share our vision.
- **Create your own version:**
Create your own version of Raitile, following the rules of the GNU General Public License v3.0 (GPLv3).
- **Switch to Raitile (later in the project)**
Get started with Raitile products.
- **Or just appreciate our work!**
Every bit of support counts!


## Project Status and Development Philosophy

Raitile is currently in its early planning stage.
No functional product has been released yet but Raitile is actively in development . 
We aim to prioritize meaningful updates over frequent releases. Security fixes, important optimizations, and highly requested quality-of-life improvements should take priority over minor changes that bring little noticeable value.

**The project is being developed gradually, with feedback from the community helping shape its direction.**


## What is a license, and which one is Raitile based on?

A license is a legal document that tells you how you can use someone else's work.
Raitile is licensed under the GNU General Public License v3.0 (GPLv3).

Thanks for supporting us!

## Server discovery DNS configuration

Before starting server discovery, configure the DNS peer's IPv4 address in
`Shop/Server/database/dns_server.json`:

```json
{
    "dns": "90.38.146.108"
}
```

Replace the temporary address with the DNS server's IPv4 address when deploying
the store. The `dns` name must match the peer's TLS certificate. Discovery
reports an error and does not start if this configuration or its IPv4 address
is missing or invalid; the configured peer is added to `known_servers.json`
automatically.

## Metadata exchange

The discovery listener exchanges the `known_users.json`, `known_servers.json`,
and `known_games.json` registries with trusted servers over mutual TLS. New
entries are merged; if the same ID has different values on two servers, the
sync is rejected and neither copy is overwritten.
Before a server can synchronize, its certificate name must already be listed
in the receiving server's `known_servers.json`. User certificates can register
their own user identity, but user clients cannot synchronize or retrieve the
server and user registries.

Game entries use the game ID as the JSON key and include a display name and
hosting server name. When a client retrieves the catalogue, the server adds
the current IPv4 address as `server_ip` so the client can reach the host:

```json
{
    "game-id-123": {
        "name": "Example game",
        "server": "shop-server-1"
    }
}
```

An authenticated, registered user can retrieve the game catalogue through
`Shop/Server/Scripts/Metadata_Exchange.py`. The Go supervisor can invoke it and
read the returned JSON from stdout, or use `--output` to save a local copy. Run
the command from the `Shop` directory; `catalog` registers the user's own
certificate identity before requesting the catalogue:

```sh
python -m Server.Scripts.Metadata_Exchange catalog \
  --server-name shop-server-1 \
  --server-ip 192.0.2.10 \
  --user-name alice \
  --certificate /path/to/user.crt \
  --private-key /path/to/user.key \
  --output /path/to/known_games.json
```

This exchange is limited to metadata; it does not transfer game files or
perform purchases. Users can retrieve the catalogue but cannot modify server
or game registries.
