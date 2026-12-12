## Compare and swap

Finally, we have *compare-and-swap* ([cas]{.smallcaps}),
sometimes called *compare-and-exchange*.
It allows us to conditionally exchange a value *if* its previous value matches the expected one.
In C and C++, as noted in C11 7.17.7.4, [cas]{.smallcaps} resembles the following,
if it were executed atomically:

```c
/* A is an atomic type. C is the non-atomic type corresponding to A */
bool atomic_compare_exchange_strong(A* obj, C* expected, C desired)
{
    if (memcmp(obj, expected, sizeof(*obj)) == 0) {
        memcpy(obj, &desired, sizeof(*obj));
        return true;
    } else {
        memcpy(expected, obj, sizeof(*obj));
        return false;
    }
}
```

The `_strong` suffix may leave you wondering if there is a corresponding "weak" [cas]{.smallcaps}.
Indeed, there is. However, we will delve into that topic later in [Spurious LL/SC failures](#spurious-llsc-failures).

Because [cas]{.smallcaps} involves an expected value comparison,
it allows [cas]{.smallcaps} operations to extend beyond just [rmw]{.smallcaps} functions.
Here's how it works: First, read the shared resource and use this value as the expected value.
Modify the private variable, and then [cas]{.smallcaps}. Compare the current shared variable with the expected shared variable.
If they match, it indicates that Modify is exclusive, and then write by swapping the shared variable with the private variable.
If they don't match, it implies that interference from another thread has occurred.
Subsequently, update the expected value with the current shared value and retry Modify in a loop.
This iterative process allows [cas]{.smallcaps} to serve as a communication mechanism between threads,
ensuring that entire [rmw]{.smallcaps} operations on shared resources are performed atomically.
As shown in @fig:atomic-types, compared with *Test-and-set* [Test and set](#test-and-set),
a thread that employs [cas]{.smallcaps} can directly use the shared resource to check.
It uses atomic [cas]{.smallcaps} to ensure that the Modify step is atomic,
coupled with a while loop to ensure that the entire [rmw]{.smallcaps} can behave atomically.

However, atomic [rmw]{.smallcaps} operations here are merely a programming tool for programmers to achieve program logic correctness.
Whether they actually execute atomically depends on how the compiler translates them into atomic instructions for a given hardware instruction set.
At the instruction level, *Exchange*, *Fetch-and-Add*, *Test-and-set*, and [cas]{.smallcaps} are different styles of atomic [rmw]{.smallcaps} instructions.
An ISA may provide only some of them,
leaving the rest to compilers to synthesize atomic [rmw]{.smallcaps} operations.
For example, in IA32/64 and IBM System/360/z architectures,
*Test-and-set* functionality is directly supported by hardware instructions.
x86 has XCHG and XADD for *Exchange* and *Fetch-and-Add*, but implements *Test-and-set* with XCHG.
Arm takes another approach, providing LL/SC (Load Linked/Store Conditional)-style instructions for all the operations,
with [cas]{.smallcaps} added in Armv8/v9-A.
