# User roles and permissions

> Generated extract of [SRS.md](SRS.md), which is authoritative. Edit `scripts/srs/` and run `build.py`.

## 3. Roles and permissions

### 3.1 Roles

| Role | Definition |
|---|---|
| Visitor | Not signed in |
| Member | Signed-in user belonging to a workspace |
| Owner | Member with management rights; every workspace has at least one |
| Operator | Person with host access; not an application web role |

### 3.2 Permission matrix (proposed values: D-11)

All actions apply within one workspace. Visitors can only register and sign in. Non-members get no access.

| Action | Member | Owner |
|---|---|---|
| View documents, topics, graph; search | Yes | Yes |
| Upload documents | Yes | Yes |
| Retry or delete a document | Own uploads | Any |
| Ask questions (when enabled) | Yes | Yes |
| View or delete own question history; rate own answers | Yes | Yes |
| View another user's questions or answers | No | No |
| Refresh topics | Yes | Yes |
| Request graph extraction | No | Yes |
| Leave workspace | Yes | Yes, unless last owner |
| Add, remove or change members | No | Yes |
| Change external processing setting | No | Yes |
| View feedback, audit events, usage and status | No | Yes |
| Delete workspace | No | Yes |

Any signed-in user may create a workspace. The operator manages users and budgets by command line and has host-level access to stored data; this must be disclosed to users.
