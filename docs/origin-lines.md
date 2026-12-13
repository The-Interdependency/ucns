# UCNS • A line of its own

Research candidate, 13 December 2026. Based on Erin Patrick Spencer’s directions. ChatGPT proposed the construction and wrote the implementations. See [the geometric constraints](origin-lines-recovery.md) for the distinctions between the directions, past experiments and the new mathematics.

**The question.** Can a whole acquire its own origin line while each constituent keeps an independent recoverable origin, even after its original description is gone?

**Answer within this family.** Yes. A new normal shared by the participants, a directed interval on it, and a translation along each participant’s origin suffice. One unordered family of marked directions describes the result. The output has no increased number of marked lines beyond the number of primitive occurrences. Only the relations change.

## Use

Download [the interactive geometry](origin-lines.html) and open the file in a modern browser. It runs offline. Compare the last two cuts, shuffle the lines and remove the outer axis. The page accepts up to 32 Unicode scalars. Its text area converts line breaks to LF. To keep a literal CR or CRLF, supply those scalars directly in Python. The Python module has no fixed length limit. Both use exact rational products.

From the repository root with the UCNS environment installed, run

```sh
.venv/bin/python -m ucns.origin_lines 'st sl'
```

Try two choices of grouping, followed by a direct append and a rigid join.

```python
from ucns.origin_lines import close, glyph, grow, hinge, observe, permute, sequence, show

x = close(sequence("s"), sequence("  "))
y = close(sequence("s "), sequence(" "))
for geometry in (x, y):
    shuffled = permute(geometry, [2, 0, 1])
    print(show(observe(shuffled)))

print(show(observe(grow(sequence("st"), glyph("q")))))
print(show(observe(hinge(sequence("st"), sequence("sl")))))
```

`sequence` gives the supplied scalars one closure. `through_space(map(glyph, text))` instead closes each nonempty run at a right angle and includes each right-angle line in the enclosing closure. In the unit Unicode profile this selects only U+0020. This is a proposed contact rule. It does not assign grammatical roles.

Use `observe` for the full inverse and `split` for one outer step. The latter returns the attachment, children in geometric order, radii and child turns. For a primitive it returns the squared foot length and the turn in the last two slots. These are outputs. Further composition accepts the triples of products directly. The formatted view uses parentheses and ⋈ for display, so a literal parenthesis or ⋈ may look like a grouping mark. The products and the output of `observe` distinguish them.

## A failure the old projection cannot resolve

Let ␠ denote one literal U+0020. Feed two *declared* constructions into the upstream two-child stack. Under both root-endpoint-v1 and exit-heading-v1, the parent rays and the full additive paths agree. The interiors still differ, as the transverse products show.

| Geometric input | K between s and first SPACE | K between spaces | Exit in scalar steps |
|---|---:|---:|---:|
| (s)(␠␠) | 1/16 | 1/8 | 83 |
| (s␠)(␠) | 1/8 | 1/16 | 83 |

The native motion histories coincide because SPACE adds no turn. The new products separate the two intact geometries. This example concerns the history projection. UCNS’s object with its original participants still attached is a stronger input. Both cuts here are deliberately supplied. Inferring a writer’s intended cut from the three characters alone is a different problem.

## Domain and equivalence

A primitive is an oriented affine line with a unit direction u, a perpendicular foot f with squared norm ρ² > 0, and a distinguished moving point v = f + tu. The rational number t measures signed, unwrapped turns. The line is f + ℝu. The rational implementation admits every rational t and every positive rational ρ². Geometric realizations can use real vectors. The Unicode specialization takes ρ² = 1 and uses ((scalar − 32) mod 1,114,112)/1,114,112. Surrogate values are holes. Only the primitive inverse can supply the scalar for display.

The input class consists of such primitives, finite nonempty ordered dyadic closures of them and binary terminal joins of them, at arbitrary finite nesting. All grouping, order, multiplicity, attachment choices and local geometry in that definition have to return. Empty input is handled separately. An arbitrary graph with shared references, overlapping supports, a semantic role or a freely chosen rigid placement is outside this class.

The observed object is a configuration of directed pairs (uₓ,vₓ) relative to the construction frame. Simultaneous orthogonal changes of basis and permutation of the pairs are immaterial. Pairing a line with its mark and the direction of that line are intrinsic. Independent relabelling of marks, arbitrary translation of the datum, reflection of the signed turn coordinate, and reduction modulo a turn can lose information. Ambient handedness under a global mirror is outside this metric. Any external coordinates that act identically on these products are equivalent here.

Only the inner products are needed. For U and V with one column per occurrence, use

```
K = UᵀU      B = UᵀV      C = VᵀV
```

These are the three blocks of one Gram matrix. In particular B need not be symmetric. They specify the vector configuration up to isometry of its span. No internal vertex, letter, source offset, arity field, stored child, token, delimiter code or ordered path accompanies them. Storage uses a quadratic number of entries. A dense dual solve takes cubic arithmetic work. Entry precision varies. This is a constructive sufficiency result, without a compactness or noise-tolerance claim.

## Generating the space

Use an orthogonal sum of the participating local spaces. This construction requires no pre-existing global alphabet center. Before binding, two distinct seed lines lie in independent orthogonal planes. At parameters a,b the squared distance is 2 + a² + b² for unit feet, hence the minimum is 2. This realizes equidistance of the 27 *lines* at √2. This distance refers to the independent seed planes before attachment. It makes no such assertion for all their marked tips. Each repetition receives a fresh isometric occurrence. The local mark identifies the seed. Every glyph uses the same operation.

For an entire child X, choose the unique shortest vector p with Uᵀp = 1. All primitive directions are independent since each has a private unit component. Thus K is positive definite and

```
p = U K⁻¹ 1
ℓ_X = v_last + ℝp
T_X = u_last · v_last
```

The last occurrence follows from the skew product below. Translation of every mark by hp changes every entry of B by h. It leaves differences among the child’s marked points exactly unchanged. This supplies a whole-object operation before any need to open the child.

Use one new unit normal e perpendicular to the child spaces. Number the participants 1…n in the act of composition only. For a stack use

```
rᵢ = 2^(i−n−1)           d = r₁
qᵢ = −Σ(j>i) rⱼ          qₙ = 0
Pᵢ = sum of earlier T     Fᵢ = sum of later T
hᵢ = Pᵢ − Fᵢ
```

The interval starts at −Σr and ends at zero. Consecutive tips differ by the incoming span. A binary hinge instead fixes both spans at 1/2 and uses h₁ = 0, h₂ = T₁. The left exit is the angular datum for the right. The particular normal placement is a new convention. Child-local radii are unchanged.

Every occurrence x of child i moves by

```
u′ₓ = uₓ + d e
v′ₓ = vₓ + hᵢ pᵢ + qᵢ e
```

The normal contributes the first span to all directions and the actual endpoint position to each mark. No new mark is appended. A closed object is ready for the very same operation again.

**The new line leaves the old space.** Let P be the orthogonal sum of the child duals and w = ‖P‖². Solving the new minimum-length condition gives p′ = (P + d w e)/(1 + d²w). Its normal component dw/(1 + d²w) is strictly positive. The direction depends on the participants’ duals and d. The q values control the marks and order. Deleting that component’s shared axis from the construction destroys the nontrivial outer contacts. A constant extra coordinate alone could not produce the skew or the contact gaps.

## Inverse and proof

1. For different children i,j the three transverse products are d², dqⱼ, qᵢqⱼ. For marks in the same child the extra contribution to B is symmetric. Consequently Bₓᵧ − Bᵧₓ has sign qⱼ − qᵢ across distinct children and keeps its internal sign within each child. Induction gives a strict order on all occurrences. A directed tie or cycle fails. Enumeration is irrelevant.
2. A primitive has K = [1]. A unary closure adds 1/4 to every K entry while leaving B and C unchanged. For multiple marks the minimum K of a branching dyadic closure is 4⁻ⁿ ≤ 1/16, or 1/4 for a hinge. Higher minima require peeling one unary closure and repeating. With one mark, subtract 1/4 until the unit value is reached. This depends on the calibrated unit frame.
3. After this removal, Kₓᵧ greater than the minimum means common immediate child. Cross-child products attain the minimum. This follows because every nonempty subconstruction has strictly positive K entries. Obtain arity, membership, attachment kind and the exact q and d. Verify every transverse entry of all three blocks.
4. Subtract the shared normal’s products in each block. Write bᵢ for the terminal diagonal of the resulting B in child i. For a stack bᵢ = Tᵢ + Pᵢ − Fᵢ, so bₙ = ΣT and bᵢ − bᵢ₋₁ = 2Tᵢ. Thus T₁ = (b₁ + bₙ)/2, and Tᵢ = (bᵢ − bᵢ₋₁)/2 thereafter. For a hinge T₁ = b₁, T₂ = b₂ − b₁. Translate by (Tᵢ − bᵢ)pᵢ. The original local products are restored exactly.
5. Repeat on the smaller constructions. At a primitive t = B₁₁ and ρ² = C₁₁ − t². Reject nonpositive squared distance. Each inverse step removes at least one closure. This proves D(E(G)) ≈ G on the specified finite family in exact arithmetic. A different admissible shape can result from damage. Without an independent target an inverse cannot distinguish that change from an intentional input.

## Motion is part of the operation

Use `grow(old, incoming, s)` with an integer or a `Fraction`. For a closed dyadic parent and an incoming participant, the old normal products can be removed directly from the matrices. Inside the stripped K, positivity means shared immediate support. Shift each supported part by −s T_new along its dual and the incoming part by s T_old along its own. Use 0 ≤ s ≤ 1, a = 1 − s/2. Replace old d and q by ad and aq − s/2. The incoming direction projects by s·ad and its terminal position is zero. The old and new geometries are independent at 0. At 1 all old spans halve and all contextual shifts match a simultaneous (n+1)-closure exactly. A compound can participate as the incoming object. To append at a new scale, first close the previous whole as one unit.

**A geometric stopping condition.** At s = 0 the two groups have zero cross product in K. For 0 < s < 1 every old/incoming K entry is c = s(ad)², strictly between 0 and 1/4. All old/old entries exceed c. A closed K must satisfy K(y,z) ≥ min(K(x,y), K(x,z)) for three different occurrences. This follows recursively from the shared nonnegative normal contribution and orthogonal summands. If an incoming pair had product below c, taking x in the old group would violate this condition.

If an incoming pair attains c, there must be at least two incoming children at the outer split. Yet all B entries from old to incoming vanish, so all incoming children would have to be the unique terminal child. This is impossible. There cannot be a unary outer layer since the minimum is below 1/4.

The only remaining possibility is a binary split between the old and incoming groups. The old group precedes the incoming one because the reverse B products are strictly negative. For a closed binary attachment the magnitude of the reverse B product against the last old mark must equal √c/2. Along the proposed move that magnitude is s²ad/2. Equality would give s² = √s, impossible strictly between 0 and 1. At s = 1 the formula above gives exactly the next closed shape. Thus this family has an intrinsic closure test along the specified append path. It says nothing about which physical path to choose or how long it takes.

## Circle, disk, sphere and lift

Use `plane`, `circuit`, `section`, `ribbon` and `projection`. The dual p and the component of the terminal mark perpendicular to p give two orthogonal axes. The latter is nonzero because it retains its primitive foot. Normalize both for this view. On this plane let D(t) = (cos 2πt, sin 2πt). With local radius r, center O, and the new normal e,

- O + rD(t) traces the circle. A preceding endpoint can serve as the next center, composing the placements epicyclically.
- O + wrD(t) with 0 ≤ w ≤ 1 fills the disk.
- Adding ±r√(1 − w²)e produces two hemispheres joined on the circumference.
- The ribbon point O + (r + b cos πt)D(t) + b sin πt e satisfies X(t+1,b) = X(t,−b) and X(t+2,b) = X(t,b).

These are explicit geometric sections. The planar projection identifies the local coordinate axes with one common display plane. It gives up the distinct orientations in the higher-dimensional space. Floating point is confined to the displayed sections. Integer winding and exact rational turns survive in the construction. Knowing only a visible point cannot determine winding, backtracking or the initial face. A chosen framed starting line is required. These sections do not force a unique dynamical transition between all physical scales.

## hmmm

**Counterexample to a stronger claim.** In stl and slt the first contextual mark is the same, −77 scalar steps. The signed sum of future turns is insensitive to their order. The full geometry still separates them. The squared distances between the first two marks differ by 2656 / 1,114,112². Inferring all of context from one scalar is falsified even here.

The exact inverse does not establish that the signed context law predicts language, that a reading of attention is endogenous, or that every required relation has this form. No extra evidence of intention can be inferred from recovering a grouping the encoder was given. The numerical precision needed to resolve the smallest outer contact grows with arity. The method has no robustness guarantee for measured, rounded inputs.
