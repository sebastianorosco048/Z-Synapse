******************************************************************
      * PROGRAM: TRX001.cbl
      * FUNCTION: Main Transaction Processor for Synapse-Z POC.
      *           Simulates moving funds from Account A to Account B.
      * FEATURES: Legacy structure with external dependencies (COPY).
      ******************************************************************
       IDENTIFICATION DIVISION.
       PROGRAM-ID. TRX001.
       AUTHOR. LUIS-M-RUBIO-ZUTA.

       ENVIRONMENT DIVISION.
       CONFIGURATION SECTION.
       SOURCE-COMPUTER. IBM-Z16.
       OBJECT-COMPUTER. IBM-Z16.

       DATA DIVISION.
       WORKING-STORAGE SECTION.
      * Input Transaction Layout (Simulating ISO 8583 fragment)
       01 WS-TRANSACTION-MSG.
          05 WS-ACC-ORIGIN     PIC X(10).
          05 WS-ACC-DEST       PIC X(10).
          05 WS-AMOUNT         PIC 9(7)V99.
          05 WS-TRANS-TYPE     PIC X(04) VALUE 'FUND'.
          05 WS-TIMESTAMP      PIC X(19).

       01 WS-SYSTEM-STATUS.
          05 WS-RESP-CODE      PIC S9(4) COMP VALUE 0.
          05 WS-ERR-MSG        PIC X(50) VALUE SPACES.

      * Infrastructure Awareness Hooks
      * These copybooks trigger Bob's deterministic SCA to map the AST.
       COPY CLIENTE.

       PROCEDURE DIVISION.
       0000-MAIN-PROCESS.
           DISPLAY '*** TRX001: STARTING LEGACY TRANSACTION PROCESS ***'.

      *    Simulating incoming data for the POC
           MOVE 'ACC-001-A' TO WS-ACC-ORIGIN.
           MOVE 'ACC-999-B' TO WS-ACC-DEST.
           MOVE 5500.00      TO WS-AMOUNT.

      *    STEP 1: FRAUD VALIDATION
      *    The logic for this is inside VALFRAUD.cpy and is spaghetti code.
           PERFORM 1000-CHECK-FRAUD-RULES.

      *    STEP 2: CHECK IF FRAUD VALIDATION REJECTED TRANSACTION
           IF WS-RESP-CODE NOT = 0
              GO TO 9999-EXIT-PROGRAM
           END-IF.

      *    STEP 3: EXECUTE FUND TRANSFER
           IF WS-AMOUNT > 0
              PERFORM 2000-UPDATE-BALANCES
           ELSE
              DISPLAY 'ERROR: INVALID AMOUNT'
              MOVE 400 TO WS-RESP-CODE
           END-IF.

           DISPLAY 'SUCCESS: TRANSACTION PROCESSED SUCCESSFULLY'.
           GO TO 9999-EXIT-PROGRAM.

      ******************************************************************
      * Fraud validation logic from VALFRAUD.cpy (inlined)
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
           EXIT.

       1400-APPROVE-TRANSACTION.
           DISPLAY 'LOG: TRANSACTION PASSED LEGACY FRAUD RULES'.
           MOVE 'N' TO FLG-SEGURO-FRAUDE
           MOVE 0 TO WS-RESP-CODE
           EXIT.

       2000-UPDATE-BALANCES.
      *    Modifying balances defined in CLIENTE.cpy
           COMPUTE BAL-ACC-A = BAL-ACC-A - WS-AMOUNT.
           COMPUTE BAL-ACC-B = BAL-ACC-B + WS-AMOUNT.
           DISPLAY 'NEW BALANCE ACC-A: ' BAL-ACC-A.

       9999-EXIT-PROGRAM.
           DISPLAY '*** TRX001: PROCESS FINISHED WITH CODE: '
                   WS-RESP-CODE.
           GOBACK.