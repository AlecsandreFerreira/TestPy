
DECLARE @IN_xfilial Char( 8)  = 'D MG 01 '
DECLARE @IN_GROUPEMPRESA Char( 2 ) =  'T1'
DECLARE @IN_COMPANIA Char( 2 )  = 'D '
DECLARE @IN_COD_UNID Char( 3 )  = 'MG '
DECLARE @IN_COD_FIL Char( 3 )   = '01 '
DECLARE @IN_mdmTenantId Char( 36 )  = 'b9df2f05cf4f4133b0db478461f16643'
DECLARE @IN_DTINI Char( 8) = ''
DECLARE @IN_DTFIM Char( 8) = ''
DECLARE @IN_DEL Char( 1 )  = 'S'
DECLARE @IN_TRANSACTION Char( 1 ) = '0'
DECLARE @OUT_RESULTADO Char( 1 )  = '0'
 
-- Declaration of variables
DECLARE @filialSED Char( 8)
DECLARE @filialSE2 Char( 8)
DECLARE @filialCT1 Char( 8)
DECLARE @filialCTT Char( 8)
DECLARE @filialSX5 Char( 8)
DECLARE @filialSA2 Char( 8)
DECLARE @filialFRV Char( 8)
DECLARE @F7I_STAMP Char( 50)
DECLARE @F7I_EXTCDH Char( 36)
DECLARE @F7I_EXTCDD Char( 36)
DECLARE @F7I_ORGSYT Char( 2)
DECLARE @F7I_DSCSYT Char( 15)
DECLARE @F7I_EMISSA Char( 8)
DECLARE @F7I_EMIS1 Char( 8)
DECLARE @F7I_HIST Char( 40)
DECLARE @F7I_TIPO Char( 3)
DECLARE @F7I_TIPDSC Char( 55)
DECLARE @F7I_PREFIX Char( 3)
DECLARE @F7I_NUM Char( 9)
DECLARE @F7I_PARCEL Char( 1)
DECLARE @F7I_MOEDA Char( 2)
DECLARE @F7I_DSCMDA Char( 10)
DECLARE @F7I_VENCTO Char( 8)
DECLARE @F7I_VENCRE Char( 8)
DECLARE @F7I_TPEVNT Char( 1)
DECLARE @F7I_FLBENF Char( 8)
DECLARE @F7I_CDBENF Char( 6)
DECLARE @F7I_LJBENF Char( 2)
DECLARE @F7I_NBENEF Char( 50)
DECLARE @F7I_TPBENF Char( 1)
DECLARE @F7I_ORBENF Char( 2)
DECLARE @F7I_FORMPG Char( 2)
DECLARE @F7I_DSCFPG Char( 55)
DECLARE @F7I_SALDO Float
DECLARE @F7I_VLPROP Float
DECLARE @F7I_VLCRUZ Float
DECLARE @F7I_CONVBS Float
DECLARE @F7I_FXRTBS Char( 1)
DECLARE @F7I_VLRCNT Float
DECLARE @F7I_CONVCT Float
DECLARE @F7I_FXRTCT Char( 1)
DECLARE @F7I_CNTCTB Char( 20)
DECLARE @F7I_DSCCTB Char( 40)
DECLARE @F7I_NATCTA Char( 2)
DECLARE @F7I_CCUSTO Char( 9)
DECLARE @F7I_DSCCCT Char( 40)
DECLARE @F7I_NATURE Char( 10)
DECLARE @F7I_NATRAT Char( 10)
DECLARE @F7I_CCDRAT Char( 9)
DECLARE @F7I_INTEGR Char( 1)
DECLARE @F7I_PAMOV Char( 1)
DECLARE @F7I_DEBITO Char( 20)
DECLARE @F7I_CCD Char( 9)
DECLARE @F7I_CCC Char( 9)
DECLARE @F7I_ITEMCT Char( 9)
DECLARE @F7I_ITEMD Char( 9)
DECLARE @F7I_ITEMC Char( 9)
DECLARE @F7I_CLVL Char( 9)
DECLARE @F7I_CLVLDB Char( 9)
DECLARE @F7I_CLVLCR Char( 9)
DECLARE @F7I_NUMBOR Char( 6)
DECLARE @EZ_MSUID Char( 36)
DECLARE @EV_MSUID Char( 36)
DECLARE @protheus_pk Char( 36 )
DECLARE @E2_FILORIG Char( 8)
DECLARE @E2_BAIXA Char( 8)
DECLARE @E2_SALDO Float
DECLARE @ABAT Float
DECLARE @E2_ACRESC Float
DECLARE @E2_DECRESC Float
DECLARE @E2_TIPO Char( 3)
DECLARE @sev_deleted Char( 1 )
DECLARE @sez_deleted Char( 1 )
DECLARE @EV_PERC Float
DECLARE @EZ_PERC Float
DECLARE @E2_VLCRUZ Float
DECLARE @E2_VALOR Float
DECLARE @CT1_CONTA Char( 20)
DECLARE @E2_CCUSTO Char( 9)
DECLARE @ED_CCD Char( 9)
DECLARE @se2_deleted Char( 1 )
DECLARE @FK7_IDDOC Char( 32)
DECLARE @maxStagingCounter Datetime
--BEGIN
   EXEC XFILIAL_33_T1 'SED' , @IN_xfilial , @filialSED output 
   EXEC XFILIAL_33_T1 'SE2' , @IN_xfilial , @filialSE2 output 
   EXEC XFILIAL_33_T1 'CT1' , @IN_xfilial , @filialCT1 output 
   EXEC XFILIAL_33_T1 'CTT' , @IN_xfilial , @filialCTT output 
   EXEC XFILIAL_33_T1 'SX5' , @IN_xfilial , @filialSX5 output 
   EXEC XFILIAL_33_T1 'SA2' , @IN_xfilial , @filialSA2 output 
   EXEC XFILIAL_33_T1 'FRV' , @IN_xfilial , @filialFRV output 
   SET @F7I_ORGSYT  = 'CP' 
   SET @F7I_DSCSYT  = 'CONTAS A PAGAR' 
   SET @maxStagingCounter  = (
   SELECT MAX ( S_T_A_M_P_ ) as maxStagingCounter 
     FROM F7IT10 
     WHERE F7I_GRPEMP  = @IN_GROUPEMPRESA  and F7I_EMPR  = @IN_COMPANIA  and F7I_UNID  = @IN_COD_UNID  and F7I_FILNEG  = @IN_COD_FIL 
      and F7I_ORGSYT  = 'CP' )
   SET @F7I_EXTCDD  = '' 
   SET @F7I_TPEVNT  = 'S' 
   SET @F7I_TPBENF  = '3' 
   SET @F7I_ORBENF  = 'CP' 
   SET @F7I_SALDO  = 0 
   SET @F7I_VLPROP  = 0 
   SET @F7I_CONVBS  = 0 
   SET @F7I_FXRTBS  = 0 
   SET @F7I_VLRCNT  = 0 
   SET @F7I_CONVCT  = 0 
   SET @F7I_FXRTCT  = 0 
   SET @F7I_CNTCTB  = '0' 
   SET @F7I_CCUSTO  = '' 
   SET @F7I_INTEGR  = '' 
   SET @F7I_PAMOV  = '' 
   IF  (TRIM ( @IN_DTINI ) <> ''  and TRIM ( @IN_DTFIM ) <> ''  and @IN_DEL  = 'S' ) 
   BEGIN 
      IF @IN_TRANSACTION  = '0' 
      BEGIN 
         begin tran 
      END 
      DELETE FROM F7IT10  WHERE F7I_EMIS1  between @IN_DTINI and @IN_DTFIM  and F7I_GRPEMP  = @IN_GROUPEMPRESA  and F7I_EMPR  = @IN_COMPANIA 
         and F7I_UNID  = @IN_COD_UNID  and F7I_FILNEG  = @IN_COD_FIL  and F7I_ORGSYT  = 'CP' 
      IF @IN_TRANSACTION  = '0' 
      BEGIN 
         commit tran 
      END 
   END 
   IF  (TRIM ( @IN_DTINI ) = ''  and TRIM ( @IN_DTFIM ) = '' ) 
   BEGIN 
      SET @IN_DTINI  = null 
      SET @IN_DTFIM  = null 
   END 
    
   -- Cursor declaration curPagarPrev
   --DECLARE curPagarPrev insensitive  CURSOR FOR 
   SELECT stamp_se2  as F7I_STAMP ,
   LOWER ( CONVERT( Char( 32 ) ,HASHBYTES ( 'MD5' , CONCAT ( TRIM(@IN_mdmTenantId) , protheus_pk , 
          E2_FILORIG )),2 )) as F7I_EXTCDH ,
          LOWER ( CONVERT( Char( 32 ) ,HASHBYTES ( 'MD5' , CONCAT ( TRIM(@IN_mdmTenantId) , protheus_pk , 
          E2_FILORIG )),2 )) as F7I_EXTCDD ,
          
           EZ_MSUID  as EZ_MSUID , EV_MSUID  as EV_MSUID , protheus_pk  as protheus_pk , 
          E2_FILORIG  as E2_FILORIG , E2_EMISSAO  as F7I_EMISSA , E2_EMIS1  as F7I_EMIS1 , COALESCE(E2_HIST ,'SEM DESCRICAO' 
   ) as F7I_DSCFPG , E2_TIPO  as F7I_TIPO , sx5_05_desc  as F7I_TIPDSC , E2_PREFIXO  as F7I_PREFIX , E2_NUM  as F7I_NUM , 
          E2_PARCELA  as F7I_PARCEL , E2_MOEDA  as F7I_MOEDA , TRIM ( DESC_MOEDA ) as F7I_DSCMDA , E2_VENCTO  as F7I_VENCTO , 
          E2_VENCREA  as F7I_VENCRE , A2_FILIAL  as F7I_FLBENF , A2_COD  as F7I_CDBENF , A2_LOJA  as F7I_LJBENF , A2_NOME  as F7I_NBENEF , 
          E2_FORMPAG  as F7I_FORMPG , COALESCE(sx5_58_desc ,'' 
   ) as F7I_DSCFPG , E2_BAIXA  as E2_BAIXA , E2_SALDO  as E2_SALDO , ABAT  as ABAT , E2_ACRESC  as E2_ACRESC , E2_DECRESC  as E2_DECRESC , 
          E2_TIPO  as E2_TIPO , sev_deleted  as sev_deleted , sez_deleted  as sez_deleted , EV_PERC  as EV_PERC , EZ_PERC  as EZ_PERC , 
          E2_VLCRUZ  as F7I_VLCRUZ , E2_VLCRUZ  as E2_VLCRUZ , E2_VALOR  as E2_VALOR , CT1_CONTA  as CT1_CONTA , COALESCE(CT1_DESC01 ,'' 
   ) as F7I_DSCCTB , COALESCE(CT1_NATCTA ,'' 
   ) as F7I_NATCTA , E2_CCUSTO  as E2_CCUSTO , ED_CCD  as ED_CCD , COALESCE(CTT_DESC01 ,'' 
   ) as F7I_DSCCCT , E2_NATUREZ  as F7I_NATURE , COALESCE(EV_NATUREZ ,'' 
   ) as F7I_NATRAT , COALESCE(EZ_CCUSTO ,'' 
   ) as F7I_CCDRAT , se2_deleted  as se2_deleted , FK7_IDDOC  as FK7_IDDOC , E2_DEBITO  as F7I_DEBITO , E2_CCD  as F7I_CCD , 
          E2_CCC  as F7I_CCC , E2_ITEMCTA  as F7I_ITEMCT , E2_ITEMD  as F7I_ITEMD , E2_ITEMC  as F7I_ITEMC , E2_CLVL  as F7I_CLVL , 
          E2_CLVLDB  as F7I_CLVLDB , E2_CLVLCR  as F7I_CLVLCR , E2_NUMBOR  as F7I_NUMBOR 
     FROM (
   SELECT
         --TRIM ( CONCAT ( @IN_GROUPEMPRESA , '|' , @IN_xfilial , '|' , se2_principal.E2_PREFIXO , '|' , se2_principal.E2_NUM , 
         --       '|' , se2_principal.E2_PARCELA , '|' , TRIM ( se2_principal.E2_TIPO ), '|' , se2_principal.E2_FORNECE , '|' , se2_principal.E2_LOJA )) as protheus_pk ,
          TRIM ( 
            CONCAT ( TRIM(@IN_GROUPEMPRESA) , '|' , 
               TRIM(@IN_xfilial) , '|' ,
               TRIM(se2_principal.E2_PREFIXO)  , '|' , 
               TRIM(se2_principal.E2_NUM)  ,  '|' , 
               TRIM(se2_principal.E2_PARCELA)  , '|' , 
               TRIM ( se2_principal.E2_TIPO ) , '|' , 
               TRIM(se2_principal.E2_FORNECE)  , '|' , 
               TRIM(se2_principal.E2_LOJA)  )
          ) as protheus_pk,  
          se2_principal.E2_FILIAL , se2_principal.E2_PREFIXO , se2_principal.E2_NUM , se2_principal.E2_PARCELA , se2_principal.E2_FORNECE , 
          se2_principal.E2_LOJA , se2_principal.E2_FILORIG , se2_principal.E2_TIPO , se2_principal.E2_NATUREZ , se2_principal.E2_CCUSTO , 
          se2_principal.E2_FORMPAG , se2_principal.E2_MOEDA , se2_principal.E2_EMISSAO , se2_principal.E2_EMIS1 , se2_principal.E2_HIST , 
          se2_principal.E2_VENCTO , se2_principal.E2_VENCREA , se2_principal.E2_BAIXA , se2_principal.E2_SALDO , se2_principal.E2_ACRESC , 
          se2_principal.E2_DECRESC , se2_principal.E2_VLCRUZ , se2_principal.E2_VALOR , se2_principal.D_E_L_E_T_  as se2_deleted , 
          se2_principal.R_E_C_N_O_  as se2_recno , se2_principal.E2_DEBITO , se2_principal.E2_CCD , se2_principal.E2_CCC , 
          se2_principal.E2_ITEMCTA , se2_principal.E2_ITEMD , se2_principal.E2_ITEMC , se2_principal.E2_CLVL , se2_principal.E2_CLVLDB , 
          se2_principal.E2_CLVLCR , se2_principal.E2_NUMBOR , se2_principal.S_T_A_M_P_  as stamp_se2 , se2_abatimentos.ABAT , 
          sx5_05_consolidate.X5_FILIAL  as sx5_05_filial , sx5_05_consolidate.X5_DESCRI  as sx5_05_desc , sx5_58_consolidate.X5_FILIAL  as sx5_58_filial , 
          sx5_58_consolidate.X5_DESCRI  as sx5_58_desc , fk7_consolidate.FK7_FILTIT , fk7_consolidate.FK7_PREFIX , fk7_consolidate.FK7_NUM , 
          fk7_consolidate.FK7_PARCEL , fk7_consolidate.FK7_TIPO , fk7_consolidate.FK7_CLIFOR , fk7_consolidate.FK7_LOJA , 
          fk7_consolidate.FK7_FILIAL , fk7_consolidate.FK7_IDDOC , fk7_consolidate.FK7_ALIAS , fk5_consolidate.FK5_FILIAL , 
          fk5_consolidate.FK5_FILORI , fk5_consolidate.FK5_IDDOC , fk5_consolidate.FK5_IDMOV , fk5_consolidate.FK5_DATA , 
          fk5_consolidate.FK5_LOTE , fk5_consolidate.FK5_TPDOC , fk5_consolidate.FK5_VALOR , fk5_consolidate.FK5_RECPAG , 
          fk5_consolidate.FK5_SEQ , fk5_consolidate.FK5_CONTA , fk5_consolidate.FK5_AGENCI , fk5_consolidate.FK5_BANCO , 
          fk5_consolidate.FK5_VLMOE2 , fk5_consolidate.FK5_TXMOED , sed.ED_CODIGO , sed.ED_FILIAL , sed.ED_DEBITO , sed.ED_CCD , 
          ct1.CT1_CONTA , ct1.CT1_FILIAL , ct1.CT1_DESC01 , ct1.CT1_NATCTA , ctt.CTT_CUSTO , ctt.CTT_FILIAL , ctt.CTT_DESC01 , 
          sev.EV_FILIAL , sev.EV_PREFIXO , sev.EV_NUM , sev.EV_PARCELA , sev.EV_TIPO , sev.EV_CLIFOR , sev.EV_LOJA , sev.EV_NATUREZ , 
          sev.EV_IDENT , sev.EV_SEQ , sev.EV_SITUACA , sev.EV_VALOR , sev.EV_PERC , sev.EV_MSUID , sev.D_E_L_E_T_  as sev_deleted , 
          sez.EZ_FILIAL , sez.EZ_PREFIXO , sez.EZ_NUM , sez.EZ_PARCELA , sez.EZ_TIPO , sez.EZ_CLIFOR , sez.EZ_CCUSTO , sez.EZ_LOJA , 
          sez.EZ_NATUREZ , sez.EZ_IDENT , sez.EZ_SEQ , sez.EZ_SITUACA , sez.EZ_MSUID , sez.EZ_VALOR , sez.EZ_PERC , sez.D_E_L_E_T_  as sez_deleted , 
          currency.DESC_MOEDA , sa2.A2_FILIAL , sa2.A2_COD , sa2.A2_LOJA , sa2.A2_NOME , RateioEZ.CountEZ , tratarateio.evdeleted , 
          tratarateio.ezdeleted 
     FROM SE2T10 se2_principal left join (
   SELECT E2_FILIAL , E2_PREFIXO , E2_NUM , E2_PARCELA , E2_FORNECE , E2_LOJA , SUM(E2_VALOR ) as ABAT 
     FROM SE2T10 se2_abatimentos
     WHERE se2_abatimentos.E2_FILIAL  = @filialSE2  and se2_abatimentos.E2_TIPO LIKE '%-'  and se2_abatimentos.D_E_L_E_T_  = ' ' 
     
     GROUP BY E2_FILIAL , E2_PREFIXO , E2_NUM , E2_PARCELA , E2_FORNECE , E2_LOJA ) se2_abatimentos ON se2_principal.E2_FILIAL  = se2_abatimentos.E2_FILIAL 
      and se2_principal.E2_PREFIXO  = se2_abatimentos.E2_PREFIXO  and se2_principal.E2_NUM  = se2_abatimentos.E2_NUM  and se2_principal.E2_PARCELA  = se2_abatimentos.E2_PARCELA 
      and se2_principal.E2_FORNECE  = se2_abatimentos.E2_FORNECE  and se2_principal.E2_LOJA  = se2_abatimentos.E2_LOJA left join SX5T10 sx5_05_consolidate ON sx5_05_consolidate.X5_FILIAL  = @filialSX5 
      and TRIM ( sx5_05_consolidate.X5_CHAVE ) = TRIM ( se2_principal.E2_TIPO ) and sx5_05_consolidate.X5_TABELA  = '05' 
      and sx5_05_consolidate.D_E_L_E_T_  = ' ' left join SX5T10 sx5_58_consolidate ON sx5_58_consolidate.X5_FILIAL  = @filialSX5 
      and TRIM ( sx5_58_consolidate.X5_CHAVE ) = TRIM ( se2_principal.E2_FORMPAG ) and TRIM ( sx5_58_consolidate.X5_TABELA ) = '58' 
     left join (
   SELECT fk7_consolidate.FK7_FILTIT , fk7_consolidate.FK7_PREFIX , fk7_consolidate.FK7_NUM , fk7_consolidate.FK7_PARCEL , 
          fk7_consolidate.FK7_TIPO , fk7_consolidate.FK7_CLIFOR , fk7_consolidate.FK7_LOJA , fk7_consolidate.FK7_FILIAL , 
          fk7_consolidate.FK7_IDDOC , fk7_consolidate.FK7_ALIAS , fk7_consolidate.D_E_L_E_T_ 
     FROM FK7T10 fk7_consolidate
     WHERE TRIM ( fk7_consolidate.FK7_ALIAS ) = 'SE2'  and fk7_consolidate.FK7_TIPO  = 'PA' ) fk7_consolidate ON se2_principal.E2_FILIAL  = fk7_consolidate.FK7_FILTIT 
      and se2_principal.E2_PREFIXO  = fk7_consolidate.FK7_PREFIX  and se2_principal.E2_NUM  = fk7_consolidate.FK7_NUM  and se2_principal.E2_PARCELA  = fk7_consolidate.FK7_PARCEL 
      and se2_principal.E2_TIPO  = fk7_consolidate.FK7_TIPO  and se2_principal.E2_FORNECE  = fk7_consolidate.FK7_CLIFOR  and se2_principal.E2_LOJA  = fk7_consolidate.FK7_LOJA 
      and se2_principal.D_E_L_E_T_  = fk7_consolidate.D_E_L_E_T_ left join (
   SELECT fk5_consolidate.FK5_FILIAL , fk5_consolidate.FK5_FILORI , fk5_consolidate.FK5_IDDOC , fk5_consolidate.FK5_IDMOV , 
          fk5_consolidate.FK5_DATA , fk5_consolidate.FK5_LOTE , fk5_consolidate.FK5_TPDOC , fk5_consolidate.FK5_VALOR , fk5_consolidate.FK5_RECPAG , 
          fk5_consolidate.FK5_SEQ , fk5_consolidate.FK5_CONTA , fk5_consolidate.FK5_AGENCI , fk5_consolidate.FK5_BANCO , 
          fk5_consolidate.FK5_VLMOE2 , fk5_consolidate.FK5_TXMOED 
     FROM FK5T10 fk5_consolidate
     WHERE  (TRIM ( fk5_consolidate.FK5_TPDOC ) = 'PA'  or TRIM ( fk5_consolidate.FK5_TPDOC ) = 'ES' )  and fk5_consolidate.D_E_L_E_T_  = ' ' 
     ) fk5_consolidate ON fk5_consolidate.FK5_FILORI  = se2_principal.E2_FILORIG  and fk5_consolidate.FK5_IDDOC  = fk7_consolidate.FK7_IDDOC 
     inner join SEDT10 sed ON sed.ED_CODIGO  = se2_principal.E2_NATUREZ  and sed.ED_FILIAL  = @filialSED  and sed.D_E_L_E_T_  = ' ' 
     left join CT1T10 ct1 ON ct1.CT1_CONTA  = sed.ED_CREDIT  and ct1.CT1_FILIAL  = @filialCT1  and ct1.D_E_L_E_T_  = ' ' 
     left join CTTT10 ctt ON  (ctt.CTT_CUSTO  = se2_principal.E2_CCUSTO  or ctt.CTT_CUSTO  = TRIM ( sed.ED_CCD ))  and ctt.CTT_FILIAL  = @filialCTT 
      and ctt.D_E_L_E_T_  = ' ' left join SEVT10 sev ON sev.EV_FILIAL  = se2_principal.E2_FILIAL  and sev.EV_PREFIXO  = se2_principal.E2_PREFIXO 
      and sev.EV_NUM  = se2_principal.E2_NUM  and sev.EV_PARCELA  = se2_principal.E2_PARCELA  and sev.EV_TIPO  = se2_principal.E2_TIPO 
      and sev.EV_CLIFOR  = se2_principal.E2_FORNECE  and sev.EV_LOJA  = se2_principal.E2_LOJA  and sev.EV_IDENT  = '1'  and sev.EV_MSUID is NOT null 
     left join SEZT10 sez ON sev.EV_FILIAL  = sez.EZ_FILIAL  and sev.EV_PREFIXO  = sez.EZ_PREFIXO  and sev.EV_NUM  = sez.EZ_NUM 
      and sev.EV_PARCELA  = sez.EZ_PARCELA  and sev.EV_TIPO  = sez.EZ_TIPO  and sev.EV_CLIFOR  = sez.EZ_CLIFOR  and sev.EV_LOJA  = sez.EZ_LOJA 
      and sev.EV_NATUREZ  = sez.EZ_NATUREZ  and sez.EZ_IDENT  = '1'  and sez.EZ_MSUID is NOT null left join (
   SELECT X6_VAR , X6_CONTEUD  AS DESC_MOEDA 
     FROM SX6T10 SX6
     WHERE SX6.X6_VAR IN ( 'MV_MOEDA1' , 'MV_MOEDA2' , 'MV_MOEDA3' , 'MV_MOEDA4' , 'MV_MOEDA5' , 'MV_MOEDA6' , 'MV_MOEDA7'  ) ) currency ON  ( (currency.X6_VAR  = 'MV_MOEDA1' 
      and CONVERT( Integer ,se2_principal.E2_MOEDA ) = 1 )  or  (currency.X6_VAR  = 'MV_MOEDA2'  and CONVERT( Integer ,se2_principal.E2_MOEDA ) = 2 
     )  or  (currency.X6_VAR  = 'MV_MOEDA3'  and CONVERT( Integer ,se2_principal.E2_MOEDA ) = 3 )  or  (currency.X6_VAR  = 'MV_MOEDA4' 
      and CONVERT( Integer ,se2_principal.E2_MOEDA ) = 4 )  or  (currency.X6_VAR  = 'MV_MOEDA5'  and CONVERT( Integer ,se2_principal.E2_MOEDA ) = 5 
     )  or  (currency.X6_VAR  = 'MV_MOEDA6'  and CONVERT( Integer ,se2_principal.E2_MOEDA ) = 6 )  or  (currency.X6_VAR  = 'MV_MOEDA7' 
      and CONVERT( Integer ,se2_principal.E2_MOEDA ) = 7 ) ) left join SA2T10 sa2 ON sa2.A2_COD  = se2_principal.E2_FORNECE 
      and sa2.A2_LOJA  = se2_principal.E2_LOJA  and sa2.A2_FILIAL  = @filialSA2 left join (
   SELECT fk5.FK5_FILORI , fk5.FK5_IDDOC , fk5.FK5_TPDOC 
     FROM FK5T10 fk5
     WHERE FK5_TPDOC  = 'ES' ) pa_mov ON pa_mov.FK5_FILORI  = se2_principal.E2_FILORIG  and pa_mov.FK5_IDDOC  = fk7_consolidate.FK7_IDDOC 
      and pa_mov.FK5_TPDOC  = 'ES'  and se2_principal.E2_FILIAL  = fk7_consolidate.FK7_FILTIT  and se2_principal.E2_PREFIXO  = fk7_consolidate.FK7_PREFIX 
      and se2_principal.E2_NUM  = fk7_consolidate.FK7_NUM  and se2_principal.E2_PARCELA  = fk7_consolidate.FK7_PARCEL  and se2_principal.E2_TIPO  = fk7_consolidate.FK7_TIPO 
      and se2_principal.E2_FORNECE  = fk7_consolidate.FK7_CLIFOR  and se2_principal.E2_LOJA  = fk7_consolidate.FK7_LOJA  and se2_principal.D_E_L_E_T_  = fk7_consolidate.D_E_L_E_T_ 
      and se2_principal.E2_TIPO  = 'PA' left join (
   SELECT SEZ.EZ_FILIAL , SEZ.EZ_CLIFOR , SEZ.EZ_LOJA , SEZ.EZ_PREFIXO , SEZ.EZ_NUM , SEZ.EZ_PARCELA , SEZ.EZ_TIPO , SEZ.EZ_NATUREZ , 
          SEZ.D_E_L_E_T_ , COUNT ( SEZ.EZ_FILIAL ) as CountEZ 
     FROM SEZT10 SEZ
     WHERE SEZ.D_E_L_E_T_  = ' ' 
     GROUP BY SEZ.EZ_FILIAL , SEZ.EZ_CLIFOR , SEZ.EZ_LOJA , SEZ.EZ_PREFIXO , SEZ.EZ_NUM , SEZ.EZ_PARCELA , SEZ.EZ_TIPO , 
          SEZ.EZ_NATUREZ , SEZ.D_E_L_E_T_ ) RateioEZ ON RateioEZ.EZ_FILIAL  = se2_principal.E2_FILORIG  and RateioEZ.EZ_CLIFOR  = se2_principal.E2_FORNECE 
      and RateioEZ.EZ_LOJA  = se2_principal.E2_LOJA  and RateioEZ.EZ_PREFIXO  = se2_principal.E2_PREFIXO  and RateioEZ.EZ_NUM  = se2_principal.E2_NUM 
      and RateioEZ.EZ_PARCELA  = se2_principal.E2_PARCELA  and RateioEZ.EZ_TIPO  = se2_principal.E2_TIPO  and RateioEZ.EZ_NATUREZ  = sev.EV_NATUREZ 
      and RateioEZ.D_E_L_E_T_  = ' ' left join (
   SELECT sev.EV_FILIAL , sev.EV_PREFIXO , sev.EV_NUM , sev.EV_PARCELA , sev.EV_TIPO , sev.EV_CLIFOR , sev.EV_LOJA , sev.EV_IDENT , 
          sev.EV_MSUID , sev.D_E_L_E_T_  as evdeleted , sez.D_E_L_E_T_  as ezdeleted 
     FROM SEVT10 sev left join SEZT10 sez ON sev.EV_FILIAL  = sez.EZ_FILIAL  and sev.EV_PREFIXO  = sez.EZ_PREFIXO  and sev.EV_NUM  = sez.EZ_NUM 
      and sev.EV_PARCELA  = sez.EZ_PARCELA  and sev.EV_TIPO  = sez.EZ_TIPO  and sev.EV_CLIFOR  = sez.EZ_CLIFOR  and sev.EV_LOJA  = sez.EZ_LOJA 
      and sev.EV_NATUREZ  = sez.EZ_NATUREZ  and sez.EZ_IDENT  = '1'  and sez.EZ_MSUID is NOT null ) tratarateio ON tratarateio.EV_FILIAL  = se2_principal.E2_FILIAL 
      and tratarateio.EV_PREFIXO  = se2_principal.E2_PREFIXO  and tratarateio.EV_NUM  = se2_principal.E2_NUM  and tratarateio.EV_PARCELA  = se2_principal.E2_PARCELA 
      and tratarateio.EV_TIPO  = se2_principal.E2_TIPO  and tratarateio.EV_CLIFOR  = se2_principal.E2_FORNECE  and tratarateio.EV_LOJA  = se2_principal.E2_LOJA 
      and tratarateio.EV_IDENT  = '1'  and tratarateio.EV_MSUID is NOT null 
     WHERE se2_principal.E2_FILIAL  = @filialSE2  and se2_principal.E2_TIPO NOT LIKE '%-'  and pa_mov.FK5_IDDOC is null  and  ( (se2_principal.S_T_A_M_P_  > @maxStagingCounter 
      or @maxStagingCounter is null )  or  (COALESCE ( se2_principal.S_T_A_M_P_ , '' ) = ''  and CONVERT( date ,se2_principal.E2_EMIS1 ) > @maxStagingCounter 
     )  or  (TRIM ( @IN_DTINI ) <> ''  and @IN_DTFIM  <> ''  and @IN_DEL  = 'S' ) )  and  ( (se2_principal.E2_EMIS1  >= COALESCE(@IN_DTINI ,CONVERT( Char( 8 ) ,DATEADD ( YEAR , 
          -   2 , GETDATE ( )),112 )
   ) and se2_principal.E2_EMIS1  <= COALESCE(@IN_DTFIM ,CONVERT( Char( 8 ) ,GETDATE ( ),112 )
   ))  or  (se2_principal.E2_BAIXA  >= COALESCE(@IN_DTINI ,CONVERT( Char( 8 ) ,DATEADD ( YEAR , -   2 , GETDATE ( )),112 )
   ) and se2_principal.E2_BAIXA  <= COALESCE(@IN_DTFIM ,CONVERT( Char( 8 ) ,GETDATE ( ),112 )
   ))  or  (se2_principal.E2_SALDO  > 0 ) ) ) PagarPrevisto