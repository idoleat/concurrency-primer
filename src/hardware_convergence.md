# Hardware convergence

Those familiar with [arm]{.smallcaps} may have noticed that all assembly shown here is for the seventh version of the architecture.
Excitingly, the eighth generation offers massive improvements for lockless code.
Since most programming languages have converged on the memory model we have been exploring,
[arm]{.smallcaps}v8 processors offer dedicated load-acquire and store-release instructions: `lda` and `stl`.
Hopefully, future [cpu]{.smallcaps} architectures will follow suit.
