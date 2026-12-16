
from engine.objects import get_commit_parent


def get_ancestors(commit_hash):
    """
    Find all ancestors of a commit.
    """

    ancestors = set()

    current = commit_hash

    while current is not None:

        ancestors.add(current)

        current = get_commit_parent(current)

    return ancestors


def find_merge_base(commit1, commit2):
    """
    Find the most recent common ancestor
    of two commits in simple single-parent history.
    """

    # Step 1: Find all ancestors of the first commit
    ancestors1 = get_ancestors(commit1)

    # Step 2: Start travelling backwards from commit2
    current = commit2

    while current is not None:

        # Step 3: Check whether this commit exists
        # in the first commit's ancestor list
        if current in ancestors1:
            return current

        # Step 4: Move to its parent
        current = get_commit_parent(current)

    return None
