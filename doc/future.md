# Future Considerations

## Planned Features

### 1. External Links Support
**Priority**: Medium  
**Description**: Allow adding external links using custom IDs prefixed with `^`, using markdown format.  
**Example**:
```bash
# Add external link with custom ID
lcard append 1 -l "[^wiki]: https://en.wikipedia.org/wiki/Zettelkasten"

# In card body, reference it as markdown link
# "For more info, see [Zettelkasten on Wikipedia][^wiki]"
```
**Use Case**: Connect internal knowledge cards with external resources like Wikipedia, research papers, documentation.

---

### 2. Update Command
**Priority**: High  
**Description**: Add `update` command to fully replace card content (not just append).  
**Example**:
```bash
# Complete replacement of card content
lcard update 1.1 -t "新标题" -b "全新的正文内容" -l "[2]: 新链接"

# Reset to empty (keep only ID)
lcard update 1.1 --clear
```
**Use Case**: Major refactoring of knowledge cards, correcting errors, reorganizing content.

**Differences from `append`**:
| Command | Action | Use Case |
|---------|--------|----------|
| `append` | Add to existing content | Add notes, new links |
| `update` | Replace all content | Refactor, correct, reorganize |

---

### 3. Disable Sequence Compression Option
**Priority**: Low  
**Description**: Add flag to `ls` command to show uncompressed sequences.  
**Example**:
```bash
# Default compressed view
lcard ls 1
# Output: 1a-c: Title

# Uncompressed view (show all cards individually)
lcard ls 1 --no-compress
# Output: 
# 1a: Title
# 1b: Title  
# 1c: Title
```
**Use Case**: Debugging, detailed card inventory, verifying individual card titles.

---

## Deferred Features

Testing & Extensions (keep simple for now, record only):
- Concurrency: not needed for local file tool
- Performance: handle <10k cards comfortably
- Export: markdown/json export might be useful later
- Search: full-text search deferred
