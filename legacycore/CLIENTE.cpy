******************************************************************
      * COPYBOOK: CLIENTE.cpy
      * FUNCTION: Defines client master data and transaction memory.
      *           Crucial for Bob's Infrastructure Awareness analysis.
      ******************************************************************
       01 CLIENT-RECORD.
          05 CLIENT-ID               PIC 9(08).
          05 CLIENT-INFO.
             10 CLIENT-NAME          PIC X(30).
             10 CLIENT-TYPE          PIC X(02).
             10 CLIENT-SEGMENT       PIC X(10).
          
          05 ACCOUNT-DATA.
             10 ACCOUNT-NUMBER       PIC X(10).
      *      Balances used for updates in TRX001
             10 BAL-ACC-A            PIC S9(09)V99 COMP-3.
             10 BAL-ACC-B            PIC S9(09)V99 COMP-3.
             10 LAST-TRANS-DATE      PIC 9(08).

          05 SECURITY-FLAGS.
      *      Target variable for Synapse-Z fraud detection logic
             10 FLG-SEGURO-FRAUDE    PIC X(01).
                88 IS-FRAUD-PROTECTED  VALUE 'Y'.
                88 NO-FRAUD-PROTECTED  VALUE 'N'.
             10 FLG-KYC-STATUS       PIC X(01).
             10 FILLER               PIC X(10).

      ******************************************************************
      * TECHNICAL NOTE: Bob uses this copybook to identify how state 
      * variables affect the deterministic logic flow.
      ******************************************************************