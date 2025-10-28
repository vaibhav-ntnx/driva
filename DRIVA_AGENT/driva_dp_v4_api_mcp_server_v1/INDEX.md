# Project Index

Complete file listing and navigation guide.

## Core Files

### main.py (880 lines)
**Purpose**: MCP server implementation.

**Contents**:
- 30 tool functions.
- 7 recovery point tools.
- 6 consistency group tools.
- 3 protected resource tools.
- 5 recovery plan job tools.
- 6 recycle bin tools.
- 3 helper tools.

**Key Sections**:
- Lines 17-257: Recovery Points.
- Lines 260-415: Consistency Groups.
- Lines 418-489: Protected Resources.
- Lines 492-601: Recovery Plan Jobs.
- Lines 604-732: Recycle Bin.
- Lines 735-878: Helper Tools.

---

## Documentation Files

### README.md (350 lines)
**Purpose**: Main project documentation.

**Contents**:
- Project overview.
- Feature list.
- Installation guide.
- Tool catalog.
- Usage examples.
- API patterns.

**Audience**: All users.

---

### QUICKSTART.md (200 lines)
**Purpose**: Getting started guide.

**Contents**:
- 5-minute setup.
- Installation steps.
- Testing instructions.
- Common operations.
- Troubleshooting.

**Audience**: New users.

---

### API_GUIDE.md (370 lines)
**Purpose**: Comprehensive API reference.

**Contents**:
- Module breakdown.
- Endpoint catalog.
- Workflow examples.
- Common patterns.
- Error handling.
- Best practices.

**Audience**: Developers, API users.

---

### EXAMPLES.md (800 lines)
**Purpose**: Practical usage examples.

**Contents**:
- Recovery point examples.
- Consistency group examples.
- Protected resource examples.
- Recovery plan job examples.
- Recycle bin examples.
- Advanced filtering.
- Production workflows.

**Audience**: Implementers, operators.

---

### dp_v4_api_mcp_server_spec.md (600 lines)
**Purpose**: Technical specification.

**Contents**:
- Architecture overview.
- API module details.
- Tool categories.
- API patterns.
- Security considerations.
- Extension points.

**Audience**: Technical architects, developers.

---

### IMPLEMENTATION_SUMMARY.md (700 lines)
**Purpose**: Implementation details.

**Contents**:
- What was built.
- Implementation approach.
- Design decisions.
- Code organization.
- Testing strategy.
- Future enhancements.

**Audience**: Developers, maintainers.

---

### PROJECT_SUMMARY.md (1000 lines)
**Purpose**: Complete project overview.

**Contents**:
- Deliverables list.
- Tool categories.
- Key features.
- Technical stack.
- Code quality metrics.
- Usage scenarios.
- Deployment options.

**Audience**: Project stakeholders, managers.

---

## Configuration Files

### pyproject.toml
**Purpose**: Python project configuration.

**Contents**:
- Project metadata.
- Dependencies (mcp[cli]>=1.17.0).
- Build system configuration.
- Entry points.

---

### claude_desktop_config.json
**Purpose**: Claude Desktop integration.

**Contents**:
- Server command configuration.
- Working directory setup.
- Environment variables.

---

### .gitignore
**Purpose**: Version control exclusions.

**Contents**:
- Python artifacts.
- Virtual environments.
- IDE files.
- Build artifacts.

---

## Testing Files

### test_server.py (150 lines)
**Purpose**: Automated testing.

**Contents**:
- 8 test cases.
- Tool output validation.
- JSON structure checks.
- Parameter verification.

**Run**: `python3 test_server.py`.

---

## Navigation Guide

### For New Users

1. Start: `QUICKSTART.md`.
2. Overview: `README.md`.
3. Examples: `EXAMPLES.md`.

### For Developers

1. Implementation: `IMPLEMENTATION_SUMMARY.md`.
2. Code: `main.py`.
3. Tests: `test_server.py`.
4. Specification: `dp_v4_api_mcp_server_spec.md`.

### For API Users

1. API Guide: `API_GUIDE.md`.
2. Examples: `EXAMPLES.md`.
3. Patterns: `README.md` (API Patterns section).

### For Project Managers

1. Summary: `PROJECT_SUMMARY.md`.
2. Overview: `README.md`.
3. Features: Check "Key Features" sections.

---

## File Size Summary

| File | Lines | Purpose |
|------|-------|---------|
| main.py | 880 | Implementation |
| PROJECT_SUMMARY.md | 1000 | Project overview |
| EXAMPLES.md | 800 | Usage examples |
| IMPLEMENTATION_SUMMARY.md | 700 | Implementation |
| dp_v4_api_mcp_server_spec.md | 600 | Specification |
| API_GUIDE.md | 370 | API reference |
| README.md | 350 | Main docs |
| QUICKSTART.md | 200 | Quick start |
| test_server.py | 150 | Tests |
| pyproject.toml | 30 | Config |
| claude_desktop_config.json | 15 | Config |
| .gitignore | 50 | VCS config |

**Total Documentation**: ~5,000 lines.
**Total Code**: ~1,030 lines.

---

## Quick Links

### Getting Started
→ [QUICKSTART.md](QUICKSTART.md).

### Main Documentation
→ [README.md](README.md).

### API Reference
→ [API_GUIDE.md](API_GUIDE.md).

### Usage Examples
→ [EXAMPLES.md](EXAMPLES.md).

### Technical Spec
→ [dp_v4_api_mcp_server_spec.md](dp_v4_api_mcp_server_spec.md).

### Implementation Details
→ [IMPLEMENTATION_SUMMARY.md](IMPLEMENTATION_SUMMARY.md).

### Project Summary
→ [PROJECT_SUMMARY.md](PROJECT_SUMMARY.md).

---

## Tool Reference

### Recovery Points
- `list_recovery_points`.
- `get_recovery_point`.
- `create_recovery_point`.
- `restore_recovery_point`.
- `replicate_recovery_point`.
- `delete_recovery_point`.
- `set_recovery_point_expiration`.

### Consistency Groups
- `list_consistency_groups`.
- `get_consistency_group`.
- `create_consistency_group`.
- `update_consistency_group`.
- `delete_consistency_group`.
- `migrate_consistency_group`.

### Protected Resources
- `get_protected_resource`.
- `restore_protected_resource`.
- `promote_protected_resource`.

### Recovery Plan Jobs
- `list_recovery_plan_jobs`.
- `get_recovery_plan_job`.
- `list_recovery_plan_job_execution_steps`.
- `list_recovery_plan_job_validation_errors`.
- `delete_recovery_plan_job`.

### Recycle Bin
- `list_recycle_bin_vms`.
- `get_recycle_bin_vm`.
- `retrieve_recycle_bin_vm`.
- `delete_recycle_bin_vm`.
- `list_recycle_bin_volume_groups`.
- `retrieve_recycle_bin_volume_group`.

### Helpers
- `list_all_available_operations`.
- `get_api_endpoint_info`.
- `get_common_patterns`.

---

## Search Guide

### Find by Topic

**Pagination**: Search for "pagination" or "$page".
**Filtering**: Search for "filter" or "OData".
**Async**: Search for "async" or "TaskReference".
**UUIDs**: Search for "uuid" or "extId".
**Headers**: Search for "NTNX-Request-Id" or "If-Match".

### Find by Operation

**Create**: Search for "create_" functions.
**List**: Search for "list_" functions.
**Get**: Search for "get_" functions.
**Update**: Search for "update_" functions.
**Delete**: Search for "delete_" functions.
**Restore**: Search for "restore_" functions.

### Find by Entity

**VMs**: Search for "vm" or "virtual machine".
**Volumes**: Search for "volume" or "volume_group".
**Recovery Points**: Search for "recovery_point" or "snapshot".
**Consistency Groups**: Search for "consistency_group".
**Protected Resources**: Search for "protected_resource".

---

## Version Information

**Project Version**: 1.0.0.
**API Version**: Nutanix Data Protection v4.0.
**MCP SDK**: 1.17.0+.
**Python**: 3.10+.

**Last Updated**: 2024-10-12.

---

## License

See project root for license information.

