# Sources

The methods that ayatsuri's code will follow, and those that its probes follow already. A function names its source in its comment. The papers are read when their phase begins.

| Method | Source | Phase |
|---|---|---|
| Skins, weights, keys, curves | Khronos Group, *glTF 2.0 Specification*, §3.7.3, §3.11 and appendix C | 1.2, 1.3, 2.1, 2.2 |
| Weights by the warmth of the bones | Baran and Popović, *Automatic Rigging and Animation of 3D Characters*, ACM Transactions on Graphics 26(3), 2007, section 4 (read) | M0, 3.1 |
| The surface's Laplacian | Meyer, Desbrun, Schröder and Barr, *Discrete Differential-Geometry Operators for Triangulated 2-Manifolds*, 2003 | M0, 3.1 |
| The Laplacian of faces with more than three corners | Bunge, Herholz, Kazhdan and Botsch, *Polygon Laplacian Made Simple*, Computer Graphics Forum 39(2), 2020; the middle is where the corners' mean is, and not where the squares of the areas are least | 3.1 |
| Cutting a face that its middle doesn't see whole | Meisters, *Polygons Have Ears*, The American Mathematical Monthly 82(6), 1975 | 3.1 |
| Its system of equations | Davis, *Direct Methods for Sparse Linear Systems*, SIAM 2006, chapter 4 | M0, 3.1 |
| The order of its unknowns | George, *Nested Dissection of a Regular Finite Element Mesh*, SIAM Journal on Numerical Analysis 10(2), 1973 | M0, 3.1 |
| Whether a bone can be seen | Möller and Trumbore, *Fast, Minimum Storage Ray/Triangle Intersection*, Journal of Graphics Tools 2(1), 1997 | M0, 3.1 |
| Down to four bones: less the fifth, and the rest by squares | ours ([ADR 0017](adr/0017-less-the-fifth-and-the-rest-by-squares.md)); what else there is: Landreneau and Schaefer, *Poisson-Based Weight Reduction of Animated Meshes*, Computer Graphics Forum 29(6), 2010 (only the abstract was read) | 3.2 |
| Weights of what lies on a surface: those of the nearest place | ours ([ADR 0018](adr/0018-what-lies-on-a-body-is-bound-like-it.md)); not chosen: Dionne and de Lasa, *Geodesic Voxel Binding for Production Character Meshes*, SCA 2013 | 3.3 |
| The probe's figure | Gibson, *Constrained Elastic Surface Nets*, MICCAI 1998 | M0 |
| Turns between two keys | Shoemake, *Animating Rotation with Quaternion Curves*, SIGGRAPH 1985; as in the specification's appendix C | M0, 2.1 |
| Easings | the cubic curves of Hermite, as in the specification's appendix C.5; which slopes, is ours ([ADR 0012](adr/0012-a-movement-is-what-gltf-can-hold.md)) | 2.1 |
| The bend of a limb of two bones | sharira's `shar64_solve_two_bone`, and the law of cosines; which way its bones turn, is ours ([ADR 0020](adr/0020-a-joint-has-one-side.md)) | 4.1 |
| From a matrix to a quaternion | Shepperd, *Quaternion from Rotation Matrix*, Journal of Guidance and Control 1(3), 1978 | 4.1 |
| When and where a foot is down, in six gaits | sharira 2.2.0; that its feet stay, by what it is told ([ADR 0021](adr/0021-feet-stay-in-every-gait.md)) | 4.2, 4.4 |
| Skeletons for a body of a given mass | sharira 2.2.0, whose lengths go with mass^0.33; how they stand is ours ([ADR 0022](adr/0022-shariras-bodies-stand-on-the-ground.md)) | 4.3 |
| Steps for a figure of another size | Alexander and Jayes, *A Dynamic Similarity Hypothesis for the Gaits of Quadrupedal Mammals*, Journal of Zoology 201(1), 1983 (only what others say of it was read) | 4.2 |
| Whether that fits a horse with hips at 1.2 m | Griffin, Kram, Wickler and Hoyt, *Biomechanical and Energetic Determinants of the Walk–Trot Transition in Horses*, Journal of Experimental Biology 207(24), 2004 (the abstract) | 4.2 |
| The middle of several turns | Buss and Fillmore, *Spherical Averages and Applications to Spherical Splines and Interpolation*, ACM Transactions on Graphics 20(2), 2001 (the abstract was read); not chosen ([ADR 0023](adr/0023-the-middle-of-turns-is-even.md)): Markley, Cheng, Crassidis and Oshman, *Averaging Quaternions*, Journal of Guidance, Control, and Dynamics 30(4), 2007 | 5.1 |
| Hair that is spread evenly | Roberts, *The Unreasonable Effectiveness of Quasirandom Sequences*, 2018, and Gonzalez, *Clustering to Minimize the Maximum Intercluster Distance*, Theoretical Computer Science 38, 1985; both by what is generally known of them, not read again | 8.3 |
| The curve of a lock | Yuksel, Schaefer and Keyser, *Parameterization and Applications of Catmull–Rom Curves*, Computer-Aided Design 43(7), 2011; its steps by Barry and Goldman, *A Recursive Evaluation Algorithm for a Class of Catmull-Rom Splines*, SIGGRAPH 1988; the same | 8.3 |
| Strands between locks | Shepard, *A Two-Dimensional Interpolation Function for Irregularly-Spaced Data*, ACM 1968; the same. How a lock turns with the skin, that this fades, and how far off it strands stay, is ours ([ADR 0035](adr/0035-hair-is-combed-by-a-few-locks.md)) | 8.3 |
| Which way a skin looks at a vertex | Max, *Weights for Computing Vertex Normals from Facet Normals*, Journal of Graphics Tools 4(2), 1999; the same. That it is exact on a ball was measured here | 8.3 |
| The nearest place on a triangle | Ericson, *Real-Time Collision Detection*, 2005, 5.1.5; the same. The reference calculation finds it in another way | 8.3 |
| How stiff a ponytail is | 3.9 GPa and 70 µm for a hair, which bend by 4.6e-9 N·m²; tawami has 8e-9 from Goldstein, Warren and Ball, 2012, for hairs of 79 µm | 8.2 |
| Numbers twice as long | Dekker, *A Floating-Point Technique for Extending the Available Precision*, Numerische Mathematik 18, 1971; Knuth, *The Art of Computer Programming* 2, section 4.2.2 | 5.1, 5.2 |
| Fades that need only one movement | after Bollo, *Inertialization: High-Performance Animation Transitions in Gears of War*, GDC 2018 (its description was read, not the talk); the polynomials follow from their values and slopes at both ends, and how much of the speed counts, is ours ([ADR 0024](adr/0024-a-fade-plays-one-movement.md)) | 5.4 |

The [plan](development/plan.md#9-methods) has links, and the sources of what was not chosen.
