import Rankings

open Rankings

-- Label range, no ties within a row, and non-consecutive positions.
example : isRanking 3 [2,3,1] = true := by decide +kernel
example : isRanking 3 [1,3,3] = false := by decide +kernel
example : isRanking 3 [0,1,2] = false := by decide +kernel
example : isRanking 3 [1,2,3,4] = false := by decide +kernel
example : inOrder [4,1,5,2,3] 4 5 3 = true := by decide +kernel
example : inOrder [4,1,5,2,3] 5 4 3 = false := by decide +kernel

private def six : List (List Nat) :=
  [[1,2,3], [1,3,2], [2,1,3], [2,3,1], [3,1,2], [3,2,1]]

example : balanced 3 1 six = true := by decide +kernel
example : balanced 3 2 (six ++ six) = true := by decide +kernel
example : balanced 3 1 (six ++ six) = false := by decide +kernel
example : balanced 3 1 ([1,3,2] :: six.tail) = false := by decide +kernel
example : balanced 9 3 (List.replicate 18 (labels 9)) = false := by decide +kernel
example : balanced 9 3 (List.replicate 18 (labels 8)) = false := by decide +kernel
