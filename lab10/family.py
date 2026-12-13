class Person:
    def __init__(self, name, born=None, died=None, mom=None, dad=None):
        self.name = name
        self.born = born
        self.died = died
        self.mom = mom
        self.dad = dad

    def is_sibling_of(self, other):
        same_mom = self.mom is not None and other.mom is not None and self.mom is other.mom
        same_dad = self.dad is not None and other.dad is not None and self.dad is other.dad
        # Half or full, we don't care
        return same_mom or same_dad
    
    def is_parent_of(self, other):
        """Return if this person is a parent of the other person."""
        return other is not None and (other.mom is self or other.dad is self)

    def is_child_of(self, other):
        """Return if this person is a child of the other person."""
        return other.is_parent_of(self)

    def is_grandparent_of(self, other):
        """Return if this person is a grandparent of another person."""
        return other is not None and (
            (other.mom is not None and self.is_parent_of(other.mom)) or
            (other.dad is not None and self.is_parent_of(other.dad)))

    #Assisted with Claude
    def is_cousin_of(self, other):
        """Return if this person is a first cousin of another person."""
        if other is None or other is self:
            return False

        if self.is_sibling_of(other):
            return False

        self_parents = [self.mom, self.dad]
        other_parents = [other.mom, other.dad]

        for self_parent in self_parents:
            if self_parent is None:
                continue
            for other_parent in other_parents:
                if other_parent is None:
                    continue
                if self_parent.is_sibling_of(other_parent):
                    return True

        return False
        

    def life_span_text(self):
        return f"({self.born or '?'}-{self.died or '?'})"
    
    def __str__(self):
        span = self.life_span_text
        mom = f"{self.mom.name if self.mom is not None else '?'}"
        dad = f"{self.dad.name if self.dad is not None else '?'}"
        return f"{self.name} {span} mom: {mom}, dad: {dad}"

    def print_family_tree(self, prefix="", level=0):
        """Print the family tree starting from this person."""
        indent = "    " * level
        print(f"{prefix}{self.name} {self.life_span_text}")
        if self.mom:
            self.mom.print_family_tree(f"  {indent}mom: ", level + 1)
        if self.dad:
            self.dad.print_family_tree(f"  {indent}dad: ", level + 1)
