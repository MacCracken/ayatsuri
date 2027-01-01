# Questions for the freeze

What the hardening came across in names and calls. None of it is changed in 0.8.0. In 0.9.0 each is decided by the maintainer, all at once, and then the list of public calls is written down and doesn't change any more without 2.0.0.

There are 225 public calls: 89 in the bundle for games, and 136 more for making models.

| # | What is uneven | Example | Proposed |
|---|---|---|---|
| F1 | **Two calls about a bone don't say so.** The list calls them `bone-end` and `bone-cold` | `ayatsuri_end(&s, hand, x, y, z)`, `ayatsuri_cold(&s, id)` | `ayatsuri_bone_end`, `ayatsuri_bone_cold`. Every model with a soft skin has to change a line or a few |
| F2 | **Problems are counted from 0**, and everything else of ours from 1: movements, marks, steps, hair. (Faces and vertices count from 0, as in katachi) | `ayatsuri_problem(&report, 0)` | from 1 |
| F3 | **A wrong number gets a wrong answer.** An unknown kind of problem is called "refused". Elsewhere the answer is 0 | `ayatsuri_problem_name(77)` | 0 |
| F4 | **A root on a triangle of a file can't be checked**, as the call doesn't say how many vertices there are | `ayatsuri_root(&h, vertices, a, b, c, u, v)` | `ayatsuri_root(&h, vertices, many, a, b, c, u, v)`, which refuses what isn't there |
| F5 | **Bones of a file are "joint 7"**, though soorat 2.4.3 knows their names | `ayatsuri_from_soorat(&r, model.skeletons, load64(model.above), model.clips, model.clip_count)` | the names come by themselves. It takes two more arguments (`model.nodes` and the numbers of the joints' nodes), and the pin of soorat |
| F6 | **Steps of a list and the calls that they stand for have different names** in six cases | `ayatsuri_bind_run` and `ayatsuri_edit_run`, `ayatsuri_bind_warm` and `ayatsuri_edit_warm` | `ayatsuri_edit_bind_run` and so on: `edit` in front of the name of the call, without exception. The words in files stay |
| F7 | **The preview of hair** is called after growing, and what it does is combing | `ayatsuri_hair_grow(&h, &s)` | `ayatsuri_hair_comb` |
