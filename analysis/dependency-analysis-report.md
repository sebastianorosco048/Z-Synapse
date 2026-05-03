# 📊 SYNAPSE-Z DEPENDENCY ANALYSIS REPORT
## Legacy COBOL Transaction Ecosystem: `legacycore/`

---

## 🔍 1. AST RECONSTRUCTION & DEPENDENCY MAPPING

### **Main Program: [`TRX001.cbl`](../legacycore/TRX001.cbl)**

**Structural Dependencies:**
```
TRX001.cbl (Main Transaction Processor)
    │
    ├─► CLIENTE.cpy (COPY statement at line 32)
    │   └─► Provides: CLIENT-RECORD structure
    │       ├─ ACCOUNT-DATA.BAL-ACC-A (used at line 108)
    │       ├─ ACCOUNT-DATA.BAL-ACC-B (used at line 109)
    │       └─ SECURITY-FLAGS.FLG-SEGURO-FRAUDE (used at lines 79, 80, 102)
    │
    └─► VALFRAUD.cpy (Conceptual - logic inlined at lines 66-104)
        └─► Fraud validation paragraphs (1000-1400 series)
```

---

## 🔗 2. INTERACTION ANALYSIS: TRX001.cbl ↔ COPYBOOKS

### **2.1 CLIENTE.cpy Integration**

| **Variable** | **Defined In** | **Used In TRX001** | **Purpose** |
|--------------|----------------|-------------------|-------------|
| [`FLG-SEGURO-FRAUDE`](../legacycore/CLIENTE.cpy:22) | CLIENTE.cpy:22 | Lines 79, 80, 102 | Fraud protection flag (state mutation) |
| [`BAL-ACC-A`](../legacycore/CLIENTE.cpy:16) | CLIENTE.cpy:16 | Line 108 | Source account balance (debit operation) |
| [`BAL-ACC-B`](../legacycore/CLIENTE.cpy:17) | CLIENTE.cpy:17 | Line 109 | Destination account balance (credit operation) |
| [`WS-ERR-MSG`](../legacycore/TRX001.cbl:28) | TRX001.cbl:28 | Line 81 | Error message buffer (local to TRX001) |

**Critical Observation:**
- [`COPY CLIENTE`](../legacycore/TRX001.cbl:32) at line 32 injects the entire `CLIENT-RECORD` structure into TRX001's WORKING-STORAGE
- Creates **tight coupling** between transaction logic and client data model
- State variables from CLIENTE.cpy are **mutated** during fraud validation (lines 80, 102)

### **2.2 VALFRAUD.cpy Relationship**

**Status:** ⚠️ **INLINED BUT NOT IMPORTED**

The fraud validation logic from [`VALFRAUD.cpy`](../legacycore/VALFRAUD.cpy) is **duplicated inline** in TRX001.cbl (lines 66-104) rather than being properly imported via COPY statement. This creates:

- **Code duplication** (identical logic in two files)
- **Maintenance risk** (changes must be synchronized manually)
- **Version drift potential** (copybook and inline code can diverge)

---

## 🚨 3. TECHNICAL DEBT ANALYSIS: VALFRAUD.cpy

### **3.1 Spaghetti Code Patterns (GO TO Anti-patterns)**

| **Line** | **Pattern** | **Severity** | **Impact** |
|----------|-------------|--------------|------------|
| [11](../legacycore/VALFRAUD.cpy:11) | `GO TO 1100-HIGH-RISK-CHECK` | 🔴 HIGH | Breaks structured flow, creates jump maze |
| [13](../legacycore/VALFRAUD.cpy:13) | `GO TO 1200-LOW-RISK-CHECK` | 🔴 HIGH | Unnecessary jump (could use ELSE) |
| [22](../legacycore/VALFRAUD.cpy:22) | `GO TO 1300-REJECT-TRANSACTION` | 🔴 HIGH | Nested jump within conditional |
| [24](../legacycore/VALFRAUD.cpy:24) | `GO TO 1400-APPROVE-TRANSACTION` | 🔴 HIGH | Nested jump within conditional |
| [30](../legacycore/VALFRAUD.cpy:30) | `GO TO 1300-REJECT-TRANSACTION` | 🔴 HIGH | Duplicate jump target |
| [32](../legacycore/VALFRAUD.cpy:32) | `GO TO 1400-APPROVE-TRANSACTION` | 🔴 HIGH | Duplicate jump target |
| [39](../legacycore/VALFRAUD.cpy:39) | `GO TO 9999-EXIT-PROGRAM` | 🔴 CRITICAL | **Cross-module jump** to TRX001 paragraph |

**Total GO TO statements:** 7 (in 46 lines of code = 15.2% density)

### **3.2 Critical Defects**

#### **DEFECT #1: Cross-Module Control Flow Violation**
```cobol
1300-REJECT-TRANSACTION.
    MOVE 403 TO WS-RESP-CODE
    GO TO 9999-EXIT-PROGRAM.  ← Line 39: Jumps to TRX001.cbl paragraph!
```
**Issue:** [`VALFRAUD.cpy`](../legacycore/VALFRAUD.cpy:39) attempts to jump to [`9999-EXIT-PROGRAM`](../legacycore/TRX001.cbl:112) which is defined in the **main program**, not the copybook. This creates:
- **Implicit coupling** between copybook and main program structure
- **Fragile architecture** (renaming 9999-EXIT-PROGRAM breaks VALFRAUD)
- **Violation of encapsulation** (copybook should not know about main program internals)

#### **DEFECT #2: Missing EXIT Statement (Fall-Through Bug)**
```cobol
1400-APPROVE-TRANSACTION.
    DISPLAY 'LOG: TRANSACTION PASSED LEGACY FRAUD RULES'.
    MOVE 'N' TO FLG-SEGURO-FRAUDE
    MOVE 0 TO WS-RESP-CODE.
    * Note: No explicit exit here  ← Line 45: Missing EXIT or GOBACK
```
**Issue:** Paragraph [`1400-APPROVE-TRANSACTION`](../legacycore/VALFRAUD.cpy:41) lacks explicit termination, causing **fall-through execution** into subsequent code. This can lead to:
- Unpredictable behavior if additional paragraphs are added below
- Difficult debugging (execution continues unexpectedly)
- Non-deterministic control flow

### **3.3 Structural Violations**

| **Violation** | **Location** | **Refactoring Need** |
|---------------|--------------|---------------------|
| **Nested GO TO chains** | Lines 11→71, 13→87 | Replace with structured IF-THEN-ELSE |
| **Magic number** | Line 10: `5000.00` | Extract to named constant `HIGH-RISK-THRESHOLD` |
| **State mutation side effects** | Lines 20, 43 | Isolate state changes in dedicated paragraph |
| **Implicit dependencies** | Lines 19, 29, 37 | Requires WS-AMOUNT, WS-TRANS-TYPE, WS-RESP-CODE from parent |
| **No error handling** | Entire module | Missing validation for null/invalid inputs |

### **3.4 Dependency Graph (VALFRAUD.cpy)**

```
VALFRAUD.cpy Dependencies:
    ├─► CLIENTE.cpy
    │   └─ FLG-SEGURO-FRAUDE (read at line 19, written at lines 20, 43)
    │
    ├─► TRX001.cbl (WORKING-STORAGE)
    │   ├─ WS-AMOUNT (read at line 10)
    │   ├─ WS-TRANS-TYPE (read at line 29)
    │   ├─ WS-RESP-CODE (written at lines 37, 44)
    │   └─ WS-ERR-MSG (written at line 21)
    │
    └─► TRX001.cbl (PROCEDURE DIVISION)
        └─ 9999-EXIT-PROGRAM (jumped to at line 39) ← ARCHITECTURAL VIOLATION
```

---

## 📈 4. MODERNIZATION IMPACT ASSESSMENT

### **Refactoring Complexity Score: 8.5/10** (High)

**Factors:**
- ✅ Small codebase (115 lines main + 46 lines copybook)
- ❌ High GO TO density (15.2%)
- ❌ Cross-module control flow
- ❌ Tight coupling with CLIENTE.cpy
- ❌ Duplicated logic (VALFRAUD inlined in TRX001)
- ❌ Missing explicit exits

### **Recommended Refactoring Strategy:**

1. **Eliminate GO TO statements** → Replace with structured EVALUATE/IF-THEN-ELSE
2. **Extract fraud validation** → Create standalone function/microservice
3. **Decouple CLIENTE.cpy** → Use DTOs for data transfer
4. **Add explicit returns** → Replace GO TO 9999-EXIT-PROGRAM with proper exits
5. **Extract magic numbers** → Define HIGH-RISK-THRESHOLD constant
6. **Implement error handling** → Add input validation and exception handling

---

## 🎯 5. SYNAPSE-Z MODERNIZATION ROADMAP

### **Target Architecture (Python Microservice)**

```python
# Proposed Clean Architecture structure
domain/
  ├─ entities/
  │  └─ client.py          # CLIENT-RECORD → Client dataclass
  ├─ use_cases/
  │  ├─ fraud_validator.py # VALFRAUD.cpy → FraudValidationUseCase
  │  └─ fund_transfer.py   # TRX001 → FundTransferUseCase
  └─ value_objects/
     └─ transaction.py     # WS-TRANSACTION-MSG → Transaction VO

infrastructure/
  └─ repositories/
     └─ client_repository.py  # CLIENTE.cpy data access
```

### **Key Transformations:**

| **COBOL Pattern** | **Python Equivalent** | **Benefit** |
|-------------------|----------------------|-------------|
| `GO TO` statements | `return` / `raise` exceptions | Structured control flow |
| `COPY CLIENTE` | Dependency injection | Loose coupling |
| `PERFORM 1000-CHECK-FRAUD-RULES` | `fraud_validator.validate(transaction)` | Testable units |
| `FLG-SEGURO-FRAUDE` mutations | Immutable state + event sourcing | Predictable behavior |
| Magic number `5000.00` | `Config.HIGH_RISK_THRESHOLD` | Configurable rules |

---

## ✅ CONCLUSION

**TRX001.cbl** demonstrates classic mainframe transaction processing with:
- ✅ Clear separation of concerns (fraud validation, balance updates)
- ❌ Tight coupling via COPY statements
- ❌ Deprecated control flow patterns (GO TO)

**VALFRAUD.cpy** exhibits severe technical debt:
- 🔴 **7 GO TO statements** creating spaghetti code
- 🔴 **Cross-module jump** violating encapsulation
- 🔴 **Missing EXIT** causing fall-through risk
- 🔴 **Duplicated logic** in TRX001.cbl

**Modernization Priority:** 🔥 **CRITICAL** - Refactor VALFRAUD.cpy first to eliminate architectural violations before migrating to microservices.

---

**Report Generated:** 2026-05-03  
**Analyzed By:** Synapse-Z-Architect Mode  
**Project:** Z-Synapse Legacy Modernization POC