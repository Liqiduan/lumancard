"""ID generation logic for auto-assigning card IDs based on relationships."""

from __future__ import annotations

from lumancard import storage
from lumancard.exceptions import CardNotFoundError
from lumancard.utils import get_root_dir, id_to_path


def _get_existing_ids(parent_id: str) -> tuple[list[str], list[str]]:
    """Get existing branch and sequence IDs under a parent.

    Args:
        parent_id: Parent card ID (e.g., '1', '1.1')

    Returns:
        Tuple of (branch_ids, sequence_ids) where:
        - branch_ids: List of existing branch IDs (e.g., ['1.1', '1.2'])
        - sequence_ids: List of existing sequence IDs (e.g., ['1a', '1b'])
    """
    return storage.list_children(parent_id)


def _get_next_branch_number(existing_branches: list[str], parent_id: str) -> int:
    """Get the next available branch number.

    Args:
        existing_branches: List of existing branch IDs
        parent_id: Parent card ID

    Returns:
        Next available branch number (e.g., 1, 2, 3)
    """
    if not existing_branches:
        return 1

    # Extract numbers from branch IDs
    numbers = []
    for branch_id in existing_branches:
        # Branch ID format: parent_id + '.' + number
        # e.g., if parent_id is '1', branch_id is '1.1'
        parts = branch_id.split('.')
        if len(parts) > len(parent_id.split('.')):
            try:
                num = int(parts[-1])
                numbers.append(num)
            except ValueError:
                pass

    if not numbers:
        return 1

    return max(numbers) + 1


def _get_next_sequence_letter(existing_sequences: list[str], parent_id: str) -> str:
    """Get the next available sequence letter.

    Args:
        existing_sequences: List of existing sequence IDs
        parent_id: Parent card ID

    Returns:
        Next available sequence letter (e.g., 'a', 'b', 'c')
    """
    if not existing_sequences:
        return 'a'

    # Extract letters from sequence IDs
    letters = []
    for seq_id in existing_sequences:
        # Sequence ID format: parent_id + letter(s)
        # e.g., if parent_id is '1', seq_id is '1a'
        suffix = seq_id[len(parent_id):]
        if suffix and suffix.isalpha():
            # Convert multi-letter suffix to ordinal
            # 'a' = 0, 'b' = 1, ..., 'z' = 25, 'aa' = 26, etc.
            value = 0
            for char in suffix.lower():
                value = value * 26 + (ord(char) - ord('a'))
            letters.append(value)

    if not letters:
        return 'a'

    next_value = max(letters) + 1

    # Convert value back to letter(s)
    if next_value < 26:
        return chr(ord('a') + next_value)
    else:
        # Handle multi-letter sequences
        result = []
        value = next_value
        while value >= 0:
            result.append(chr(ord('a') + (value % 26)))
            value = value // 26 - 1
            if value < 0:
                break
        return ''.join(reversed(result))


def generate_fork_id(parent_id: str) -> str:
    """Generate the next branch ID (fork) under a parent.

    Creates a new branch by incrementing the branch number.
    Example: parent '1' with existing branches '1.1', '1.2' -> returns '1.3'

    Args:
        parent_id: Parent card ID (e.g., '1', '1.1')

    Returns:
        New branch ID (e.g., '1.3', '1.1.2')

    Raises:
        CardNotFoundError: If parent card doesn't exist
    """
    # Verify parent exists
    parent_path = id_to_path(parent_id)
    if not storage.card_exists(parent_path):
        raise CardNotFoundError(parent_id)

    # Get existing branches
    existing_branches, _ = _get_existing_ids(parent_id)

    # Get next branch number
    next_number = _get_next_branch_number(existing_branches, parent_id)

    # Generate new branch ID
    return f"{parent_id}.{next_number}"


def generate_seq_id(parent_id: str) -> str:
    """Generate the next sequence ID under a parent.

    Creates a new sequence by incrementing the letter suffix.
    Example: parent '1' with existing sequences '1a', '1b' -> returns '1c'

    Args:
        parent_id: Parent card ID (e.g., '1', '1.1')

    Returns:
        New sequence ID (e.g., '1c', '1.1d')

    Raises:
        CardNotFoundError: If parent card doesn't exist
    """
    # Verify parent exists
    parent_path = id_to_path(parent_id)
    if not storage.card_exists(parent_path):
        raise CardNotFoundError(parent_id)

    # Get existing sequences
    _, existing_sequences = _get_existing_ids(parent_id)

    # Get next sequence letter
    next_letter = _get_next_sequence_letter(existing_sequences, parent_id)

    # Generate new sequence ID
    return f"{parent_id}{next_letter}"


def generate_sub_id(parent_id: str) -> str:
    """Generate the next sub-card ID under a parent.

    Creates a new sub-card by adding a level.
    Example: parent '1' -> returns '1.1', parent '1.1' -> returns '1.1.1'

    Args:
        parent_id: Parent card ID (e.g., '1', '1.1')

    Returns:
        New sub-card ID (e.g., '1.1', '1.1.1')

    Raises:
        CardNotFoundError: If parent card doesn't exist
    """
    # Verify parent exists
    parent_path = id_to_path(parent_id)
    if not storage.card_exists(parent_path):
        raise CardNotFoundError(parent_id)

    # Get existing branches (sub-cards are branches)
    existing_branches, _ = _get_existing_ids(parent_id)

    # Find the next available number for this level
    next_number = _get_next_branch_number(existing_branches, parent_id)

    # Generate new sub-card ID
    return f"{parent_id}.{next_number}"
