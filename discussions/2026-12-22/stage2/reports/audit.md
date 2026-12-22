# Audit of wording: each finding against the module

| Check | Returned by | Computed | Inside | Fails | Counts | Condition written |
|---|---|---|---|---|---|---|
| `X-reference-station` | opus, sonnet | True | True | True | True | nowhere |
| `H3b-free-sign` | sonnet | True | True | True | True | elsewhere |
| `X1-pinned` | opus, sonnet | True | True | True | True | nowhere |
| `X1-stronger` | opus, sonnet | True | False | True | False | n/a |
| `X1-unequal` | opus | True | True | True | True | nowhere |
| `X1-merger` | sonnet | True | True | True | True | nowhere |
| `X2-direction` | opus | True | True | True | True | nowhere |
| `X2-direction` | opus, sonnet | True | True | True | True | nowhere |
| `X2-entry` | sonnet | True | True | True | True | elsewhere |
| `X2-entry-prices` | opus | True | True | True | True | elsewhere |
| `X2-equal-rival` | sonnet | True | True | True | True | elsewhere |
| `X2-order` | opus, sonnet | True | True | True | True | elsewhere |
| `X2-equal-threat` | opus, sonnet | True | True | True | True | elsewhere |
| `X3-two-thirds` | opus, sonnet | True | True | True | True | elsewhere |
| `X3-two-thirds-base` | opus, sonnet | True | True | True | True | elsewhere |
| `X3-together` | opus, sonnet | True | True | True | True | elsewhere |
| `X3-order-of-moves` | opus, sonnet | True | True | True | True | elsewhere |
| `X3-two-tolls` | opus, sonnet | True | True | True | True | elsewhere |
| `X3-sloping-demand` | opus | True | True | False | False | n/a |
| `X3-history` | opus | True | False | True | False | n/a |

## `X-reference-station`: effort is negative and rises with the number of carriers; the point is not a maximum

- Point: B = 1, k = 1, v = 2, S_0 = 1; one carrier and four
- Effort is -1 with one carrier and 2 with four. The second-order determinant in passengers and effort is 2*B*k - v**2, here -2. With 2 B k > v^2 effort is positive and falls from one carrier on: True. A comment of the module and the substitution the check makes carry B k (m + 1) > v^2; no statement, assumption or page does.
- Words that close it: when effort is costly enough for the problem to have a maximum, 2 B k > v^2.

## `H3b-free-sign`: the expression is the effort part of the change; entry also moves the airport term

- Point: delta = 1, M = 12, beta = theta = 1, H_a from 1/2 to 1/3, v and omega unchanged
- The expression gives 0; traffic goes from 4 to 9/2, so delay on the route rises by 1/2.
- Written elsewhere: the statement H3a-moderation of the same module gives the airport term.
- Words that close it: through effort, with traffic at the airport unchanged.

## `X1-pinned`: for z above M/(m + 1) the fringe would fly a negative number

- Point: M = 1, beta = theta = 1/2, z = 1/2, two carriers (Sonnet) and three (Opus), s to infinity
- Fringe flights in the limit: -1/2 with two carriers, -1 with three; the dominant shares add to 2 and 3. The sign is that of -E*(-M + m*z + z). With the fringe out, three carriers fly 3/4 (0.75) in all, which depends on m, and a fringe flight would lose 1/4 (0.25).
- Words that close it: while the fringe flies: z < M/(m + 1).

## `X1-stronger`: when the carrier that becomes better is the weaker one, the index falls while traffic rises

- Point: M = 1, beta = theta = 1/2, s = 1; values 1.1 and 0.9, the second rises to 0.92 or to 1.1
- Traffic and index start at 5/6 (0.8333) and 272/625 (0.4352); they go to 21/25 (0.84) and 185/441 (0.4195) (0.92), and to 9/10 (0.9) and 32/81 (0.3951) (1.1). The point starts from unequal carriers. Assumptions X1.1 and X1.2 make them equal unless a check says otherwise, and the check moves one carrier up from there, so the carrier that becomes better is never the weaker one.
- Written elsewhere: assumptions X1.1 and X1.2.
- Words that close it: starting from equal carriers.

## `X1-unequal`: with three carriers the weakest would fly a negative number, and traffic moves

- Point: M = 1, beta = theta = 1/2, s = 1; three carriers worth 1.2, 1.0 and 0.8
- The third carrier's flights come out at -3/20 (-0.15). With it out, the other two and the fringe fly 9/10 (0.9) (the weaker of the two flies 1/5 (0.2), a first flight of the third would lose 1/10 (0.1), the fringe's margin is 1/10 (0.1)), against 7/8 (0.875) with three equal carriers. With two carriers both fly while the gap is below M (1 - r)/3: True.
- Words that close it: while every dominant carrier still flies.

## `X1-merger`: for a large saving the other dominant carrier and the fringe would fly negative numbers

- Point: M = 1, beta = theta = 1/2, s = 1, three carriers, Sigma = 0.8
- After the merger the outsider's flights come out at -1/5 (-0.2) and traffic at 11/10 (1.1), above the M/(beta + theta) = 1 at which the fringe stops. The interior solution holds for a saving below (1 - r) M: True. With the outsider and the fringe out and the merged carrier flying 1, neither gains by moving (grid of 2001 points each: True); traffic is then 1, against 7/8 (0.875) before.
- The sentence: the direction the sentence states survives at the point: traffic rises from 7/8 (0.875) to 1; only the size the check derives does not apply.
- Words that close it: while the other carriers and the fringe still fly: Sigma < (1 - r) M.

## `X2-direction`: the stated bound does not make the incumbent's problem alone concave when psi > g/2

- Point: g = 1/2, psi = 1, v = 1, k = 0.4 (quantities)
- The stated bound is 8/25 (0.32), below k. Alone, the second derivative of profit net of the cost of effort is -k + v**2/2, here 1/10 (0.1): the effort kept without a rival is a minimum. v^2/2 less the stated bound is g*v**2*(g - 2*psi)*(g**2 + 2*g*psi - 8)/(2*(g - 2)**2*(g + 2)**2), positive when psi > g/2. The check names k > v^2/2 only as the claim it rejects.
- Words that close it: and k > v^2/2, which is the larger bound when psi > g/2.

## `X2-direction`: the stated bound is the one for quantities; in prices the problem is not concave under it

- Point: prices, psi = 0, v = 1, k = 0.8; g = 0.8 (Opus); g = 0.9 with A_I = 3/8, A_N = 4/5 (Sonnet)
- In prices the second derivative of the incumbent's profit is 2 v^2 (2 - g^2 - g psi)^2/((4 - g^2)^2 (1 - g^2)) - k (checked: True). At g = 0.8 the stated bound is 625/882 (0.7086) and the one for prices 7225/7938 (0.9102); at g = 0.9, 80000/101761 (0.7862) and 2832200/1933459 (1.465). At the second point the effort kept alone is 5/8 (0.625), the marginal value there is 303741/3866918 (0.07855), and the effort that solves the condition against the entrant is 1085875/2142388 (0.5069): it moves against the marginal value.
- Words that close it: in quantities; in prices the bound is k > 2 v^2 (2 - g^2 - g psi)^2/((4 - g^2)^2 (1 - g^2)).

## `X2-entry`: above the threshold the effort that solves the condition rises when k is below the bound

- Point: quantities, g = 0.9, psi = 0, v = 1, k = 0.6, A_I = 1/6, A_N = 0.85
- The entrant's strength is 17/20 (0.85), above the threshold 6471/8000 (0.8089), and the marginal value at the effort kept alone, 5/6 (0.8333), is -2961/203522 (-0.01455). The effort that solves the condition against the entrant is 37000/40593 (0.9115). k is below the bound of X2-direction, 80000/101761 (0.7862), so the problem is not concave there.
- Written elsewhere: the statement X2-direction, just before it, and the page.
- Words that close it: with effort costly enough (X2-direction).

## `X2-entry-prices`: the threshold is the one for psi = 0, which the sentence does not say

- Point: prices, g = 1/2, psi = 1, t = 0.4
- The threshold is 109/224 (0.4866) and both sell between 2/7 (0.2857) and 7/2 (3.5), so t = 0.4 should raise punctuality. The marginal value has sign -1 with psi = 1 and 1 with psi = 0.
- Written elsewhere: the statement X2-entry, which the sentence continues, opens with psi = 0, and so does the docstring of the threshold.
- Words that close it: with psi = 0.

## `X2-equal-rival`: an equal entrant raises the effort that solves the condition when k is below the bound

- Point: quantities, g = 0.9, psi = 0, v = 1, k = 0.55, A_I = 1/11, A_N = 1
- The marginal value at the effort kept alone, 10/11 (0.9091), is -1251/18502 (-0.06761), and the effort that solves the condition against the entrant is 6320000/5286919 (1.195). k is above v^2/2 and below the bound of X2-direction, 80000/101761 (0.7862).
- Written elsewhere: the statement X2-direction and the page.
- Words that close it: with effort costly enough (X2-direction).

## `X2-order`: with psi at or above g/2 no entrant's threat raises punctuality: there is no such range

- Point: quantities, g = 1/2; psi = 1/2 (Opus) and psi = 0.3 (Sonnet); every t at which both sell
- At 39 strengths between g/2 and 2/g the marginal value of effort under a threat has signs [-1] with psi = 1/2 and [-1] with psi = 0.3; with psi = 0 and t = 0.6 it has sign 1. The module's own check X2-shared proves the same for every psi above g/2.
- Written elsewhere: X2-entry and X2-threat, whose thresholds the sentence compares, open with psi = 0; X2-shared states the other case.
- Words that close it: with psi = 0.

## `X2-equal-threat`: the threshold in g is the one for psi = 0, which the sentence does not say

- Point: quantities, t = 1, psi = 1/2; g = 0.8 (Opus) and g = 0.9 (Sonnet)
- Both values of g are above 0.56, and the marginal value under the threat of an equal entrant has sign -1 and -1; with psi = 0 at g = 0.8 it has sign 1.
- Written elsewhere: X2-threat opens with psi = 0; the docstring of the threshold says so.
- Words that close it: with psi = 0.

## `X3-two-thirds`: a toll of 2/3 of the damage does not restore efficient traffic when demand slopes

- Point: M = 3, beta = 1, theta = 1, a leader and a follower
- Efficient traffic is 1 and the damage there 1. A toll of 2/3 gives traffic 7/8 (0.875); the toll that restores it is 1/3 (0.3333).
- Written elsewhere: the docstring of the game and the page say fares are given; the statement X3-sloping-demand gives the toll once demand slopes.
- Words that close it: with fares given (beta = 0).

## `X3-two-thirds-base`: the fractions 4/9 and 3/4 hold only with fares given

- Point: M = 3, beta = 1, theta = 1, a leader and a follower
- Untaxed traffic is 9/8 (1.125). The toll that restores efficient traffic is 8/27 (0.2963) of the damage there, not 4/9, and 2/3 of that damage cuts traffic to 27/32 (0.8438) of the efficient level, not 3/4.
- Written elsewhere: the docstring of the game and the page say fares are given; the statement X3-sloping-demand gives the toll once demand slopes.
- Words that close it: with fares given (beta = 0).

## `X3-together`: the single toll is not 1/2 of the damage when demand slopes

- Point: M = 3, beta = 1, theta = 1, two carriers that move together
- The toll that restores efficient traffic is 0 of the damage: the two already fly the efficient total. A toll of 1/2 would cut traffic to 5/6 (0.8333).
- Written elsewhere: the docstring of the game and the page say fares are given; the statement X3-sloping-demand gives the toll once demand slopes.
- Words that close it: with fares given (beta = 0).

## `X3-order-of-moves`: the single toll is not 1 - 1/N of the damage when demand slopes

- Point: M = 3, beta = 1, theta = 1, a leader and a follower (N = 3)
- The toll is 1/3 (0.3333) of the damage, not 2/3. The second half of the sentence, that the airport behaves like N carriers that move together, holds with any slope: True.
- Written elsewhere: the docstring of the game and the page say fares are given; the statement X3-sloping-demand gives the toll once demand slopes.
- Words that close it: with fares given (beta = 0).

## `X3-two-tolls`: the two tolls of chapter 3 give neither the efficient total nor equal flights when demand slopes

- Point: M = 3, beta = 1, theta = 1; tolls of 3/4 and 1/2 of the damage
- The leader flies 1/2 (0.5) and the follower 3/8 (0.375), 7/8 (0.875) in all against 1. With beta = 0 they fly 3/4 (0.75) and 3/4 (0.75), which add to the efficient 3/2 (1.5).
- Written elsewhere: the docstring of the game and the page say fares are given; the statement X3-sloping-demand gives the toll once demand slopes.
- Words that close it: with fares given (beta = 0).

## `X3-sloping-demand`: the charge is negative when beta > 2 theta, and the sentence calls it a toll

- Point: M = 5, beta = 3, theta = 1, a leader and a follower
- The charge is -1/3 (-0.3333) and with it traffic is the efficient 1: the formula of the sentence holds. The module declares the charge as a real number, and E1-toll-sign of the first module says of the same formula that it is a subsidy below the efficient number of carriers.
- Written elsewhere: the statement E1-toll-sign of the first module.

## `X3-history`: a carrier given more slots than it wants leaves some idle, so the rule does not fix the total

- Point: gamma = 1, theta = 0.1, A_1 = 1, A_2 = 0.4; every slot given to the second carrier
- Efficient flights are 4/5 and 1/5. Holding all the slots, the second carrier would fly 1/3 (0.3333); its last slot is worth -4/5 (-0.8). At that point the number of slots does not bind, and assumption X3.2 says it binds.
- Written elsewhere: assumption X3.2.
- Words that close it: by any rule under which every slot is flown.
