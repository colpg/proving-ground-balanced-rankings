namespace Rankings

/-- Rows list the labels in order from first to last. -/
def labels (n : Nat) : List Nat := (List.range n).map Nat.succ

def isRanking (n : Nat) (row : List Nat) : Bool :=
  row.length == n && (labels n).all (fun x => row.contains x)

/-- A subsequence; the three positions need not be adjacent. -/
def inOrder (row : List Nat) (a b c : Nat) : Bool :=
  decide (row.idxOf a < row.idxOf b) && decide (row.idxOf b < row.idxOf c)

/-- Count rows with multiplicity. No condition that different rows be distinct. -/
def balanced (n copies : Nat) (rows : List (List Nat)) : Bool :=
  rows.length == 6 * copies && rows.all (isRanking n) &&
  (labels n).all fun a =>
    (labels n).all fun b =>
      (labels n).all fun c =>
        a == b || b == c || a == c ||
          rows.countP (fun row => inOrder row a b c) == copies

def Possible (n copies : Nat) : Prop :=
  ∃ rows : List (List Nat), balanced n copies rows = true

end Rankings
