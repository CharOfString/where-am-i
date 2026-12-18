# Where Am I?
## Introduction
When working on other software development projects, I often needed the terminal to display my current path so that I could copy it.

I know that on UNIX there is a command `whoami` that tells who you are, so I decide to do a `whereami` to tell you where you are.

## Why Not Use `pwd`?
Oh, you're absolutely right, that's the correct command! So the purpose of this software is for me to have some fun, haha...

Alright, serious why did I make this thing? The first time I used Linux was back when I was in junior high. For some reason, I just couldn't seem to remember the `pwd` command, though I had no trouble remembering `whoami` (I don't know why). If I’d had an alias called `whereami` back then (I didn’t even know how to write a bash alias back in that time) I would have been absolutely thrilled...

So the project is actually a joke (source code is even shorter than the `Makefile`), but it's also my little gift to my younger self. Oh well, I missed my Good old days...

## Build
To build the ELF with `make`:
```bash
$ make
```

The artifacts are located in `build/whereami`.

To do a cleanup:
```bash
$ make clean
```

---

If you do want to build it manually w/ `ocamlc`:
```bash
$ ocamlc src/main.ml -o whereami
```

Even build manually, you may also use `make clean` for cleanup, but you will need to delete the ELF manually.

## Packaging
### Note
You must have OCaml installed. For installing OCaml, see: https://ocaml.org/install#linux_mac_bsd

### Debian
```bash
$ dpkg-buildpackage -us -uc -b
```
You may find your artifacts in the parent directlry.

### Arch Linux
```bash
$ cd packaging/arch
$ makepkg -si
```

## COPYING
This project is licensed under MIT. You may obtain a license [here](./COPYING).

Third-party components and their licenses are documented in
[THIRD_PARTY_NOTICES.md](./THIRD_PARTY_NOTICES.md).
