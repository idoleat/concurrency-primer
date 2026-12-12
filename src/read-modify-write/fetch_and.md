## Fetch and...

Transform [rmw]{.smallcaps} to directly modify the shared variable (such as addition, subtraction,
or bitwise [and]{.smallcaps}, [or]{.smallcaps}, [xor]{.smallcaps}) and return its previous value,
all as part of a single atomic operation.
Compared with *Exchange* in [Exchange](#exchange), when programmers only need to make a simple modification to the shared variable,
they can use *Fetch-and...*.
