# Ports and processes

The machine may be running other projects. A listener or process you start must not take over, hide or stop theirs.

## Before starting anything that listens

1. Ask whether a server is needed at all. To look at a file, open the file.
2. Do not choose a port number yourself. Ask the operating system for a free one (port `0`) and read the real port from the program's output.
3. If the project documents a fixed port, check that it is free on every address first, using the operating system's listening-socket listing and the container runtime's port listing. If anything is listening there, it is not yours: use another port.
4. Bind to the loopback address only, never to all interfaces, unless the user asks.
5. Do not assume a start failed. Check whether your process is listening before trying again, and stop it before trying another port.

## Other owners' ports

Before opening or calling a local port you did not start, find out which process or container owns it. If it belongs to something outside the current task, do not use, call or change it.

## Every process you start

1. Record its process id and purpose right after starting it.
2. Stop it when the step is done and before you finish, unless the user asked to keep it. Confirm it is gone.
3. Background shells, watchers, tunnels and log followers count.
4. Never stop a process you did not start, including containers, tool servers and other projects' programs.

## Temporary files

Keep them in one directory per task under the system temporary location, tell the user which directories you created, and delete them only with the user's approval.
