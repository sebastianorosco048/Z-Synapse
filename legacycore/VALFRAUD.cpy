******************************************************************
      * COPYBOOK: VALFRAUD.cpy
      * FUNCTION: Legacy fraud validation logic (Spaghetti Code).
      *           Designed to test Bob's structural refactoring.
      ******************************************************************
       1000-CHECK-FRAUD-RULES.
           DISPLAY 'DEBUG: ENTERING VALFRAUD MODULE'.
           
      *    RULE 1: High amount detection
           IF WS-AMOUNT > 5000.00
              GO TO 1100-HIGH-RISK-CHECK
           ELSE
              GO TO 1200-LOW-RISK-CHECK
           END-IF.

       1100-HIGH-RISK-CHECK.
           DISPLAY 'DEBUG: HIGH RISK DETECTED - CHECKING FLAGS'.
      *    Dependency on CLIENTE.cpy variable
           IF FLG-SEGURO-FRAUDE = 'N'
              MOVE 'Y' TO FLG-SEGURO-FRAUDE
              MOVE 'HIGH AMOUNT WITHOUT PROTECTION' TO WS-ERR-MSG
              GO TO 1300-REJECT-TRANSACTION
           ELSE
              GO TO 1400-APPROVE-TRANSACTION
           END-IF.

       1200-LOW-RISK-CHECK.
           DISPLAY 'DEBUG: LOW RISK - CHECKING SYSTEM STATUS'.
           IF WS-TRANS-TYPE NOT = 'FUND'
              GO TO 1300-REJECT-TRANSACTION
           ELSE
              GO TO 1400-APPROVE-TRANSACTION
           END-IF.

       1300-REJECT-TRANSACTION.
           DISPLAY 'LOG: TRANSACTION FLAGGED AS POTENTIAL FRAUD'.
           MOVE 403 TO WS-RESP-CODE
      *    Spaghetti jump back to main logic
           GO TO 9999-EXIT-PROGRAM.

       1400-APPROVE-TRANSACTION.
           DISPLAY 'LOG: TRANSACTION PASSED LEGACY FRAUD RULES'.
           MOVE 'N' TO FLG-SEGURO-FRAUDE
           MOVE 0 TO WS-RESP-CODE.
      *    Note: No explicit exit here, which could cause a "fall through" 
      *    error in legacy systems. Bob will catch this!