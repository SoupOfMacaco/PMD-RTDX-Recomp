"""What the recompiler needs to know about the game it is building, beyond its code.

One place for the choices that depend on the game rather than on the instruction set, so that
the tools stay the same from one game to the next.
"""

# The game has a garbage collector that finds live objects by scanning each thread's guest stack
# and registers (Unity's IL2CPP: Boehm). A reference held only in a C local of a recompiled
# function is invisible to it, and the object is freed while in use. With this on, every function
# brings the whole context up to date before each call (tools/regcache.py: `careful`), so a
# callee's prologue saves its caller's callee-saved registers on the guest stack, as on the
# console. Costs a few stores a call; a game without such a collector leaves it off.
GC_ROOTS = True
