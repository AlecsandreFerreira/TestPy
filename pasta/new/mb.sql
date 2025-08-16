
declare @IN_xfilial Char( 8) = 'D MG 01'
declare @IN_GROUPEMPRESA Char( 12 ) = 'T1'
declare @IN_COMPANIA Char( 12 ) = 'D '
declare @IN_COD_UNIT Char( 12 ) = 'MG'
declare @IN_COD_FIL Char( 12 ) = '01'
declare @IN_DTINI Char( 8) = ''
declare @IN_DTFIM Char( 8) = ''
declare @IN_DEL Char( 1 ) = 'S'
declare @IN_TRANSACTION Char( 1 ) = '0'
declare @OUT_RESULTADO Char( 01 )  = '0'
 
-- Declaration of variables
DECLARE @filialSA6 Char( 8)
DECLARE @filialFK5 Char( 8)
DECLARE @filialFK8 Char( 8)
DECLARE @F7N_FILIAL Char( 8)
DECLARE @F7N_EXTCDH Char( 32)
DECLARE @F7N_EXTCDD Char( 32)
DECLARE @F7N_DATA Char( 8)
DECLARE @F7N_VALOR Float
DECLARE @F7N_NATURE Char( 10)
DECLARE @F7N_TPEVNT Char( 1)
DECLARE @F7N_BENEF Char( 2)  = 'MB'
DECLARE @F7N_TPDOC Char( 2)
DECLARE @F7N_DOC Char( 50)
DECLARE @F7N_HISTOR Char( 40)
DECLARE @F7N_CCUSTO Char( 9)
DECLARE @F7N_CNTCTB Char( 1)  = '0'
DECLARE @F7N_ORGSYT Char( 2)  = 'MB'
DECLARE @F7N_DSCSYT Char( 20)
DECLARE @F7N_TXMOED Float
DECLARE @F7N_ORIGEM Char( 10)
DECLARE @F7N_DTDISP Char( 8)
DECLARE @F7N_DEBITO Char( 20)
DECLARE @F7N_CREDIT Char( 20)
DECLARE @F7N_CCD Char( 9)
DECLARE @F7N_CCC Char( 9)
DECLARE @F7N_ITEMD Char( 9)
DECLARE @F7N_ITEMC Char( 9)
DECLARE @F7N_CLVLDB Char( 9)
DECLARE @F7N_CLVLCR Char( 9)
DECLARE @F7N_MOEDA Char( 2)
DECLARE @F7N_DSCMDA Char( 10)
DECLARE @F7N_BANCO Char( 3)
DECLARE @F7N_AGENCIA Char( 5)
DECLARE @F7N_CONTA Char( 10)
DECLARE @F7N_FLXF01 Char( 30)
DECLARE @F7N_FLXF02 Char( 30)
DECLARE @F7N_FLXF03 Char( 30)
DECLARE @F7N_FLXF04 Char( 30)
DECLARE @F7N_FLXF05 Char( 30)
DECLARE @F7N_GRPEMP Char( 2)
DECLARE @F7N_EMPR Char( 8)
DECLARE @F7N_UNID Char( 8)
DECLARE @F7N_FILNEG Char( 8)
DECLARE @F7N_MSUID Char( 36)
DECLARE @F7N_STAMP Char( 50)
DECLARE @data_inicio Char( 8 )
DECLARE @data_fim Char( 8 )
DECLARE @FK5_RECPAG Char( 1)
DECLARE @FK5_ORDREC Char( 6)
DECLARE @FK5_DOC Char( 50)
DECLARE @FK5_NUMCH Char( 15)
DECLARE @FK5_HISTOR Char( 40)
DECLARE @S_T_A_M_P_FK5 Char( 50)
DECLARE @FK5_DATA Char( 8)
--BEGIN
   SET @OUT_RESULTADO  = '0' 
   SET @F7N_GRPEMP  = @IN_GROUPEMPRESA 
   SET @F7N_EMPR  = @IN_COMPANIA 
   SET @F7N_UNID  = @IN_COD_UNIT 
   SET @F7N_FILNEG  = @IN_COD_FIL 
   EXEC XFILIAL_33_T1 'SA1' , @IN_xfilial , @filialSA6 output 
   EXEC XFILIAL_33_T1 'FK5' , @IN_xfilial , @filialFK5 output 
   EXEC XFILIAL_33_T1 'FK8' , @IN_xfilial , @filialFK8 output 
   IF  (TRIM ( @IN_DTINI ) <> ''  and TRIM ( @IN_DTFIM ) <> ''  and @IN_DEL  = 'S' ) 
   BEGIN 
      IF @IN_TRANSACTION  = '0' 
      BEGIN 
         begin tran 
      END 
      DELETE FROM F7NT10  WHERE F7N_DATA  between @IN_DTINI and @IN_DTFIM  and F7N_GRPEMP  = @IN_GROUPEMPRESA  and F7N_EMPR  = @IN_COMPANIA 
         and F7N_UNID  = @IN_COD_UNIT  and F7N_FILNEG  = @IN_COD_FIL 
      IF @IN_TRANSACTION  = '0' 
      BEGIN 
         commit tran 
      END 
   END 
   IF @IN_DTINI  = '' 
   BEGIN 
      SET @data_inicio  = CONVERT( Char( 8 ) ,DATEADD ( YEAR , -   2 , GETDATE ( )),112 )
   END 
   ELSE 
   BEGIN 
      SET @data_inicio  = @IN_DTINI 
   END 
   IF @IN_DTFIM  = '' 
   BEGIN 
      SET @data_fim  = CONVERT( Char( 8 ) ,GETDATE ( ),112 )
   END 
   ELSE 
   BEGIN 
      SET @data_fim  = @IN_DTFIM 
   END 
    
   -- Cursor declaration curMovBancario
   --DECLARE curMovBancario insensitive  CURSOR FOR 
   SELECT 'slanew' slanew, 'new' tst_comum, 'only2_new' only2_new, * FROM (
   SELECT FK5_DATA  as F7N_DATA , TRIM ( 
   CAST( A6_MOEDA 
    AS  Char( 2 ) 
    ) ) as F7N_MOEDA , (
   SELECT TRIM ( X6_CONTEUD )
     FROM SX6T10 
     WHERE X6_FIL  = ''  and X6_VAR  = CONCAT ( 'MV_MOEDA' , TRIM ( 
   CAST( A6_MOEDA 
    AS  Char( 2 ) 
    ) ))) F7N_DSCMDA , FK5_VALOR  as F7N_VALOR , FK5_NATURE  as F7N_NATURE , FK5_BANCO  as F7N_BANCO , FK5_AGENCI  as F7N_AGENCIA , 
          FK5_CONTA  as F7N_CONTA , FK5_RECPAG  as FK5_RECPAG , FK5_TPDOC  as F7N_TPDOC , FK5_ORDREC  as FK5_ORDREC , FK5_DOC  as FK5_DOC , 
          FK5_NUMCH  as FK5_NUMCH , FK5_HISTOR  as FK5_HISTOR , S_T_A_M_P_FK5  as S_T_A_M_P_FK5 , FK5_CCUSTO  as F7N_CCUSTO , 
          
   CAST( FK5_TXMOED 
    AS  Float 
    )  as F7N_TXMOED , FK5_IDMOV  as F7N_EXTCDH , FK5_IDMOV  as F7N_EXTCDD , FK5_ORIGEM  as F7N_ORIGEM , COALESCE ( FK8_DEBITO , 
          '' ) as F7N_DEBITO , COALESCE ( FK8_CREDIT , '' ) as F7N_CREDIT , COALESCE ( FK8_CCD , '' ) as F7N_CCD , COALESCE ( FK8_CCC , 
          '' ) as F7N_CCC , COALESCE ( FK8_ITEMD , '' ) as F7N_ITEMD , COALESCE ( FK8_ITEMC , '' ) as F7N_ITEMC , COALESCE ( FK8_CLVLDB , 
          '' ) as F7N_CLVLDB , COALESCE ( FK8_CLVLCR , '' ) as F7N_CLVLCR , FK5_DTDISP  as F7N_DTDISP 
     FROM (
   SELECT stg.FK5_FILIAL , stg.FK5_BANCO , stg.FK5_AGENCI , stg.FK5_CONTA , stg.FK5_IDMOV , stg.FK5_DATA , stg.FK5_VALOR , 
          stg.FK5_NATURE , stg.FK5_RECPAG , stg.FK5_TPDOC , stg.FK5_ORDREC , stg.FK5_DOC , stg.FK5_NUMCH , stg.FK5_HISTOR , 
          stg.FK5_CCUSTO , stg.FK5_TXMOED , stg.FK5_VLMOE2 , stg.FK5_ORIGEM , stg.FK5_DTDISP , stg.S_T_A_M_P_  as S_T_A_M_P_FK5 , 
          stg.D_E_L_E_T_ , sa6.A6_FILIAL , sa6.A6_COD , sa6.A6_AGENCIA , sa6.A6_NUMCON , sa6.A6_MOEDA , fk8.FK8_FILIAL , 
          fk8.FK8_IDMOV , fk8.FK8_DEBITO , fk8.FK8_CREDIT , fk8.FK8_CCD , fk8.FK8_CCC , fk8.FK8_ITEMD , fk8.FK8_ITEMC , fk8.FK8_CLVLDB , 
          fk8.FK8_CLVLCR 
     FROM FK5T10 stg inner join SA6T10 sa6 ON sa6.A6_FILIAL  = @FilialSA6  and sa6.A6_COD  = stg.FK5_BANCO  and sa6.A6_AGENCIA  = stg.FK5_AGENCI 
      and sa6.A6_NUMCON  = stg.FK5_CONTA left join FK8T10 fk8 ON stg.FK5_FILIAL  = fk8.FK8_FILIAL  and stg.FK5_IDMOV  = fk8.FK8_IDMOV 
     inner join (
   SELECT MAX ( S_T_A_M_P_ ) AS maxStagingCounter 
     FROM F7NT10 
     WHERE F7N_GRPEMP  = @IN_GROUPEMPRESA  and F7N_EMPR  = @IN_COMPANIA  and F7N_UNID  = @IN_COD_UNIT  and F7N_FILNEG  = @IN_COD_FIL 
     ) max_stg_counter ON 'X'  = 'X' 
     WHERE stg.FK5_FILIAL  = @filialFK5  and  ( (RTRIM ( stg.FK5_ORIGEM )IN ( 'FINA100' , 'FINI100G' , 'FINA550' , 'FINA171' , 
          'FINA181' , 'FINA887' , 'FINA085A'  )  or  ( (TRIM ( stg.FK5_LOTE ) <> ''  and stg.FK5_RECPAG  = 'P'  and TRIM ( stg.FK5_TPDOC ) = 'DB' 
      and TRIM ( stg.FK5_IDDOC ) = ''  and TRIM ( stg.FK5_ORIGEM ) = 'FINA200' ) )  or  (TRIM ( COALESCE(stg.FK5_NUMCH ,'' 
   )) <> ''  and RTRIM ( stg.FK5_TPDOC )IN ( 'CH' , 'ES'  ) ) ) ) 
   --and  (COALESCE ( stg.S_T_A_M_P_ , '' ) > COALESCE ( max_stg_counter.maxStagingCounter , 
   --       '' ) or  (COALESCE ( stg.S_T_A_M_P_ , '' ) = ''  and CONVERT( datetime ,stg.FK5_DATA ,121 ) > COALESCE ( max_stg_counter.maxStagingCounter , 
   --       '' ))
   --)
   and  (stg.FK5_DATA  >= @data_inicio  and stg.FK5_DATA  <= @data_fim ) 
) Mov
) as MM WHERE TRIM(F7N_EXTCDD) <> '444ECD24E1214F11A24A005056ACF625'