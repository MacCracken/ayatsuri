# 002 — Bone numbers of one or two bytes need a stride in the file

**Affects**: bones in glTF (phase 2.2).

The numbers of a vertex's bones, `JOINTS_0`, are bytes or 16-bit words. Four of them lie on boundaries of four bytes without a gap, so one would leave out the `byteStride` of their buffer view. **The editions of glTF 2.0 differ
about that**, read on 2026-12-28:

- The [published one](https://registry.khronos.org/glTF/specs/2.0/glTF-2.0.html), §3.6.2.4, asks only that the elements lie on such boundaries. Khronos's validator 2.0.0-dev.3.10 follows it.
- The [newer text](https://github.com/KhronosGroup/glTF/blob/main/specification/2.0/Specification.adoc) in Khronos's repository demands more: "either the component type byte size MUST be a multiple of four or the buffer view's
  byte stride MUST be defined". soorat follows this one, and refuses a file without: "a vertex attribute accessor is not 4-byte aligned".

**With `byteStride` written, both are content.** The probe P1 found this because it asked two readers. One isn't enough to say that a file is right.
