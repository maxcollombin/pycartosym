# Generated from vendor/cartosymcss-grammar/CartoSymCSSGrammar.g4 by ANTLR 4.13.2
# encoding: utf-8
from antlr4 import *
from io import StringIO
import sys
if sys.version_info[1] > 5:
	from typing import TextIO
else:
	from typing.io import TextIO

def serializedATN():
    return [
        4,1,43,379,2,0,7,0,2,1,7,1,2,2,7,2,2,3,7,3,2,4,7,4,2,5,7,5,2,6,7,
        6,2,7,7,7,2,8,7,8,2,9,7,9,2,10,7,10,2,11,7,11,2,12,7,12,2,13,7,13,
        2,14,7,14,2,15,7,15,2,16,7,16,2,17,7,17,2,18,7,18,2,19,7,19,2,20,
        7,20,2,21,7,21,2,22,7,22,2,23,7,23,2,24,7,24,2,25,7,25,2,26,7,26,
        2,27,7,27,2,28,7,28,2,29,7,29,2,30,7,30,1,0,5,0,64,8,0,10,0,12,0,
        67,9,0,1,0,1,0,5,0,71,8,0,10,0,12,0,74,9,0,1,0,3,0,77,8,0,1,1,1,
        1,1,1,1,2,1,2,1,2,1,2,1,2,1,3,1,3,1,3,3,3,90,8,3,1,3,3,3,93,8,3,
        1,3,1,3,1,3,1,4,1,4,1,4,1,4,1,5,1,5,1,5,1,5,1,6,1,6,1,6,1,6,1,6,
        5,6,111,8,6,10,6,12,6,114,9,6,1,7,5,7,117,8,7,10,7,12,7,120,9,7,
        1,7,1,7,3,7,124,8,7,1,7,1,7,1,7,3,7,129,8,7,1,7,3,7,132,8,7,1,7,
        1,7,1,8,1,8,1,8,1,8,1,8,3,8,141,8,8,1,9,1,9,1,9,1,9,1,9,1,9,5,9,
        149,8,9,10,9,12,9,152,9,9,1,10,1,10,1,10,1,10,1,10,1,10,1,10,1,10,
        1,10,1,10,1,10,1,10,1,10,1,10,1,10,1,10,1,10,1,10,3,10,172,8,10,
        1,10,1,10,1,10,1,10,1,10,1,10,1,10,1,10,1,10,1,10,1,10,1,10,1,10,
        1,10,1,10,1,10,1,10,1,10,1,10,1,10,1,10,1,10,1,10,1,10,1,10,1,10,
        1,10,1,10,1,10,1,10,1,10,1,10,1,10,1,10,1,10,1,10,1,10,1,10,1,10,
        1,10,1,10,1,10,5,10,216,8,10,10,10,12,10,219,9,10,1,11,3,11,222,
        8,11,1,11,1,11,3,11,226,8,11,1,11,3,11,229,8,11,1,11,1,11,1,11,1,
        11,3,11,235,8,11,1,11,3,11,238,8,11,1,11,3,11,241,8,11,1,12,1,12,
        1,12,1,12,1,12,1,12,1,12,1,12,1,12,1,12,1,12,5,12,254,8,12,10,12,
        12,12,257,9,12,1,13,1,13,1,13,1,13,1,14,1,14,1,14,1,14,1,14,1,14,
        5,14,269,8,14,10,14,12,14,272,9,14,1,15,1,15,3,15,276,8,15,1,16,
        1,16,1,16,1,16,1,16,1,16,1,16,1,16,1,16,5,16,287,8,16,10,16,12,16,
        290,9,16,1,17,1,17,1,17,1,17,1,17,3,17,297,8,17,1,18,1,18,3,18,301,
        8,18,1,18,3,18,304,8,18,1,19,1,19,1,20,1,20,3,20,310,8,20,1,20,1,
        20,1,20,3,20,315,8,20,1,20,3,20,318,8,20,1,21,1,21,1,21,1,21,1,21,
        1,21,5,21,326,8,21,10,21,12,21,329,9,21,1,22,1,22,1,22,1,22,1,22,
        1,23,1,23,1,23,1,23,1,23,1,23,5,23,342,8,23,10,23,12,23,345,9,23,
        1,24,1,24,1,25,1,25,1,26,1,26,1,27,1,27,1,28,1,28,1,29,1,29,1,29,
        1,29,1,29,1,29,1,29,1,29,1,29,1,29,1,29,1,29,1,29,1,29,1,29,3,29,
        372,8,29,1,30,1,30,1,30,3,30,377,8,30,1,30,0,8,12,18,20,24,28,32,
        42,46,31,0,2,4,6,8,10,12,14,16,18,20,22,24,26,28,30,32,34,36,38,
        40,42,44,46,48,50,52,54,56,58,60,0,2,1,0,33,34,1,0,28,31,414,0,65,
        1,0,0,0,2,78,1,0,0,0,4,81,1,0,0,0,6,86,1,0,0,0,8,97,1,0,0,0,10,101,
        1,0,0,0,12,105,1,0,0,0,14,118,1,0,0,0,16,140,1,0,0,0,18,142,1,0,
        0,0,20,171,1,0,0,0,22,240,1,0,0,0,24,242,1,0,0,0,26,258,1,0,0,0,
        28,262,1,0,0,0,30,275,1,0,0,0,32,277,1,0,0,0,34,296,1,0,0,0,36,303,
        1,0,0,0,38,305,1,0,0,0,40,317,1,0,0,0,42,319,1,0,0,0,44,330,1,0,
        0,0,46,335,1,0,0,0,48,346,1,0,0,0,50,348,1,0,0,0,52,350,1,0,0,0,
        54,352,1,0,0,0,56,354,1,0,0,0,58,371,1,0,0,0,60,376,1,0,0,0,62,64,
        3,8,4,0,63,62,1,0,0,0,64,67,1,0,0,0,65,63,1,0,0,0,65,66,1,0,0,0,
        66,72,1,0,0,0,67,65,1,0,0,0,68,71,3,4,2,0,69,71,3,6,3,0,70,68,1,
        0,0,0,70,69,1,0,0,0,71,74,1,0,0,0,72,70,1,0,0,0,72,73,1,0,0,0,73,
        76,1,0,0,0,74,72,1,0,0,0,75,77,3,12,6,0,76,75,1,0,0,0,76,77,1,0,
        0,0,77,1,1,0,0,0,78,79,5,40,0,0,79,80,5,39,0,0,80,3,1,0,0,0,81,82,
        3,2,1,0,82,83,5,10,0,0,83,84,3,20,10,0,84,85,5,4,0,0,85,5,1,0,0,
        0,86,87,3,2,1,0,87,89,5,1,0,0,88,90,3,28,14,0,89,88,1,0,0,0,89,90,
        1,0,0,0,90,92,1,0,0,0,91,93,5,4,0,0,92,91,1,0,0,0,92,93,1,0,0,0,
        93,94,1,0,0,0,94,95,5,2,0,0,95,96,5,4,0,0,96,7,1,0,0,0,97,98,5,3,
        0,0,98,99,5,39,0,0,99,100,5,38,0,0,100,9,1,0,0,0,101,102,5,3,0,0,
        102,103,5,39,0,0,103,104,5,38,0,0,104,11,1,0,0,0,105,106,6,6,-1,
        0,106,107,3,14,7,0,107,112,1,0,0,0,108,109,10,1,0,0,109,111,3,14,
        7,0,110,108,1,0,0,0,111,114,1,0,0,0,112,110,1,0,0,0,112,113,1,0,
        0,0,113,13,1,0,0,0,114,112,1,0,0,0,115,117,3,16,8,0,116,115,1,0,
        0,0,117,120,1,0,0,0,118,116,1,0,0,0,118,119,1,0,0,0,119,121,1,0,
        0,0,120,118,1,0,0,0,121,123,5,1,0,0,122,124,3,10,5,0,123,122,1,0,
        0,0,123,124,1,0,0,0,124,128,1,0,0,0,125,126,3,28,14,0,126,127,5,
        4,0,0,127,129,1,0,0,0,128,125,1,0,0,0,128,129,1,0,0,0,129,131,1,
        0,0,0,130,132,3,12,6,0,131,130,1,0,0,0,131,132,1,0,0,0,132,133,1,
        0,0,0,133,134,5,2,0,0,134,15,1,0,0,0,135,141,5,39,0,0,136,137,5,
        5,0,0,137,138,3,20,10,0,138,139,5,6,0,0,139,141,1,0,0,0,140,135,
        1,0,0,0,140,136,1,0,0,0,141,17,1,0,0,0,142,143,6,9,-1,0,143,144,
        3,34,17,0,144,145,3,34,17,0,145,150,1,0,0,0,146,147,10,1,0,0,147,
        149,3,34,17,0,148,146,1,0,0,0,149,152,1,0,0,0,150,148,1,0,0,0,150,
        151,1,0,0,0,151,19,1,0,0,0,152,150,1,0,0,0,153,154,6,10,-1,0,154,
        172,3,34,17,0,155,172,3,38,19,0,156,172,3,44,22,0,157,172,3,40,20,
        0,158,172,3,22,11,0,159,160,5,7,0,0,160,161,3,20,10,0,161,162,5,
        8,0,0,162,172,1,0,0,0,163,164,3,50,25,0,164,165,3,20,10,11,165,172,
        1,0,0,0,166,167,3,48,24,0,167,168,3,20,10,6,168,172,1,0,0,0,169,
        172,3,18,9,0,170,172,3,2,1,0,171,153,1,0,0,0,171,155,1,0,0,0,171,
        156,1,0,0,0,171,157,1,0,0,0,171,158,1,0,0,0,171,159,1,0,0,0,171,
        163,1,0,0,0,171,166,1,0,0,0,171,169,1,0,0,0,171,170,1,0,0,0,172,
        217,1,0,0,0,173,174,10,12,0,0,174,175,3,52,26,0,175,176,3,20,10,
        13,176,216,1,0,0,0,177,178,10,10,0,0,178,179,3,54,27,0,179,180,3,
        20,10,11,180,216,1,0,0,0,181,182,10,9,0,0,182,183,3,56,28,0,183,
        184,3,20,10,10,184,216,1,0,0,0,185,186,10,8,0,0,186,187,3,58,29,
        0,187,188,3,20,10,9,188,216,1,0,0,0,189,190,10,7,0,0,190,191,3,60,
        30,0,191,192,3,20,10,0,192,193,5,26,0,0,193,194,3,20,10,8,194,216,
        1,0,0,0,195,196,10,5,0,0,196,197,5,26,0,0,197,216,3,20,10,6,198,
        199,10,4,0,0,199,200,5,27,0,0,200,216,3,20,10,5,201,202,10,3,0,0,
        202,203,5,24,0,0,203,204,3,20,10,0,204,205,5,25,0,0,205,206,3,20,
        10,3,206,216,1,0,0,0,207,208,10,19,0,0,208,209,5,3,0,0,209,216,5,
        39,0,0,210,211,10,13,0,0,211,212,5,5,0,0,212,213,3,36,18,0,213,214,
        5,6,0,0,214,216,1,0,0,0,215,173,1,0,0,0,215,177,1,0,0,0,215,181,
        1,0,0,0,215,185,1,0,0,0,215,189,1,0,0,0,215,195,1,0,0,0,215,198,
        1,0,0,0,215,201,1,0,0,0,215,207,1,0,0,0,215,210,1,0,0,0,216,219,
        1,0,0,0,217,215,1,0,0,0,217,218,1,0,0,0,218,21,1,0,0,0,219,217,1,
        0,0,0,220,222,5,39,0,0,221,220,1,0,0,0,221,222,1,0,0,0,222,223,1,
        0,0,0,223,225,5,1,0,0,224,226,3,32,16,0,225,224,1,0,0,0,225,226,
        1,0,0,0,226,228,1,0,0,0,227,229,5,4,0,0,228,227,1,0,0,0,228,229,
        1,0,0,0,229,230,1,0,0,0,230,241,5,2,0,0,231,232,5,39,0,0,232,234,
        5,7,0,0,233,235,3,32,16,0,234,233,1,0,0,0,234,235,1,0,0,0,235,237,
        1,0,0,0,236,238,5,4,0,0,237,236,1,0,0,0,237,238,1,0,0,0,238,239,
        1,0,0,0,239,241,5,8,0,0,240,221,1,0,0,0,240,231,1,0,0,0,241,23,1,
        0,0,0,242,243,6,12,-1,0,243,244,5,39,0,0,244,255,1,0,0,0,245,246,
        10,2,0,0,246,247,5,3,0,0,247,254,5,39,0,0,248,249,10,1,0,0,249,250,
        5,5,0,0,250,251,3,36,18,0,251,252,5,6,0,0,252,254,1,0,0,0,253,245,
        1,0,0,0,253,248,1,0,0,0,254,257,1,0,0,0,255,253,1,0,0,0,255,256,
        1,0,0,0,256,25,1,0,0,0,257,255,1,0,0,0,258,259,3,24,12,0,259,260,
        5,25,0,0,260,261,3,20,10,0,261,27,1,0,0,0,262,263,6,14,-1,0,263,
        264,3,26,13,0,264,270,1,0,0,0,265,266,10,1,0,0,266,267,5,4,0,0,267,
        269,3,26,13,0,268,265,1,0,0,0,269,272,1,0,0,0,270,268,1,0,0,0,270,
        271,1,0,0,0,271,29,1,0,0,0,272,270,1,0,0,0,273,276,3,26,13,0,274,
        276,3,20,10,0,275,273,1,0,0,0,275,274,1,0,0,0,276,31,1,0,0,0,277,
        278,6,16,-1,0,278,279,3,30,15,0,279,288,1,0,0,0,280,281,10,2,0,0,
        281,282,5,4,0,0,282,287,3,30,15,0,283,284,10,1,0,0,284,285,5,9,0,
        0,285,287,3,30,15,0,286,280,1,0,0,0,286,283,1,0,0,0,287,290,1,0,
        0,0,288,286,1,0,0,0,288,289,1,0,0,0,289,33,1,0,0,0,290,288,1,0,0,
        0,291,297,5,39,0,0,292,297,3,36,18,0,293,297,5,22,0,0,294,297,5,
        23,0,0,295,297,5,21,0,0,296,291,1,0,0,0,296,292,1,0,0,0,296,293,
        1,0,0,0,296,294,1,0,0,0,296,295,1,0,0,0,297,35,1,0,0,0,298,300,5,
        37,0,0,299,301,5,35,0,0,300,299,1,0,0,0,300,301,1,0,0,0,301,304,
        1,0,0,0,302,304,5,36,0,0,303,298,1,0,0,0,303,302,1,0,0,0,304,37,
        1,0,0,0,305,306,5,38,0,0,306,39,1,0,0,0,307,309,5,5,0,0,308,310,
        3,42,21,0,309,308,1,0,0,0,309,310,1,0,0,0,310,311,1,0,0,0,311,318,
        5,6,0,0,312,314,5,7,0,0,313,315,3,42,21,0,314,313,1,0,0,0,314,315,
        1,0,0,0,315,316,1,0,0,0,316,318,5,8,0,0,317,307,1,0,0,0,317,312,
        1,0,0,0,318,41,1,0,0,0,319,320,6,21,-1,0,320,321,3,20,10,0,321,327,
        1,0,0,0,322,323,10,1,0,0,323,324,5,9,0,0,324,326,3,20,10,0,325,322,
        1,0,0,0,326,329,1,0,0,0,327,325,1,0,0,0,327,328,1,0,0,0,328,43,1,
        0,0,0,329,327,1,0,0,0,330,331,5,39,0,0,331,332,5,7,0,0,332,333,3,
        46,23,0,333,334,5,8,0,0,334,45,1,0,0,0,335,336,6,23,-1,0,336,337,
        3,20,10,0,337,343,1,0,0,0,338,339,10,1,0,0,339,340,5,9,0,0,340,342,
        3,20,10,0,341,338,1,0,0,0,342,345,1,0,0,0,343,341,1,0,0,0,343,344,
        1,0,0,0,344,47,1,0,0,0,345,343,1,0,0,0,346,347,5,17,0,0,347,49,1,
        0,0,0,348,349,7,0,0,0,349,51,1,0,0,0,350,351,5,32,0,0,351,53,1,0,
        0,0,352,353,7,1,0,0,353,55,1,0,0,0,354,355,7,0,0,0,355,57,1,0,0,
        0,356,372,5,10,0,0,357,372,5,11,0,0,358,372,5,12,0,0,359,372,5,13,
        0,0,360,372,5,14,0,0,361,372,5,15,0,0,362,372,5,16,0,0,363,364,5,
        17,0,0,364,372,5,16,0,0,365,372,5,18,0,0,366,367,5,18,0,0,367,372,
        5,17,0,0,368,372,5,19,0,0,369,370,5,17,0,0,370,372,5,19,0,0,371,
        356,1,0,0,0,371,357,1,0,0,0,371,358,1,0,0,0,371,359,1,0,0,0,371,
        360,1,0,0,0,371,361,1,0,0,0,371,362,1,0,0,0,371,363,1,0,0,0,371,
        365,1,0,0,0,371,366,1,0,0,0,371,368,1,0,0,0,371,369,1,0,0,0,372,
        59,1,0,0,0,373,377,5,20,0,0,374,375,5,17,0,0,375,377,5,20,0,0,376,
        373,1,0,0,0,376,374,1,0,0,0,377,61,1,0,0,0,38,65,70,72,76,89,92,
        112,118,123,128,131,140,150,171,215,217,221,225,228,234,237,240,
        253,255,270,275,286,288,296,300,303,309,314,317,327,343,371,376
    ]

class CartoSymCSSGrammar ( Parser ):

    grammarFileName = "CartoSymCSSGrammar.g4"

    atn = ATNDeserializer().deserialize(serializedATN())

    decisionsToDFA = [ DFA(ds, i) for i, ds in enumerate(atn.decisionToState) ]

    sharedContextCache = PredictionContextCache()

    literalNames = [ "<INVALID>", "'{'", "'}'", "'.'", "';'", "'['", "']'", 
                     "'('", "')'", "','", "'='", "'<>'", "'<'", "'<='", 
                     "'>'", "'>='", "<INVALID>", "<INVALID>", "<INVALID>", 
                     "<INVALID>", "<INVALID>", "<INVALID>", "<INVALID>", 
                     "<INVALID>", "'?'", "':'", "<INVALID>", "<INVALID>", 
                     "'*'", "'/'", "<INVALID>", "'%'", "'^'", "'-'", "'+'", 
                     "<INVALID>", "<INVALID>", "<INVALID>", "<INVALID>", 
                     "<INVALID>", "'@'" ]

    symbolicNames = [ "<INVALID>", "LCBR", "RCBR", "DOT", "SEMI", "LSBR", 
                      "RSBR", "LPAR", "RPAR", "COMMA", "EQ", "NEQ", "LT", 
                      "LTEQ", "GT", "GTEQ", "IN", "NOT", "IS", "LIKE", "BETWEEN", 
                      "NULL", "TRUE", "FALSE", "QUESTION", "COLON", "AND", 
                      "OR", "MUL", "DIV", "IDIV", "MOD", "POW", "MINUS", 
                      "PLUS", "UNIT", "HEX_LITERAL", "NUMERIC_LITERAL", 
                      "CHARACTER_LITERAL", "IDENTIFIER", "AT_SIGN", "COMMENT", 
                      "LINE_COMMENT", "WS" ]

    RULE_styleSheet = 0
    RULE_variable = 1
    RULE_variableDef = 2
    RULE_variableControl = 3
    RULE_metadata = 4
    RULE_stylingRuleName = 5
    RULE_stylingRuleList = 6
    RULE_stylingRule = 7
    RULE_selector = 8
    RULE_tuple = 9
    RULE_expression = 10
    RULE_expInstance = 11
    RULE_lhValue = 12
    RULE_propertyAssignment = 13
    RULE_propertyAssignmentList = 14
    RULE_propertyAssignmentInferred = 15
    RULE_propertyAssignmentInferredList = 16
    RULE_idOrConstant = 17
    RULE_expConstant = 18
    RULE_expString = 19
    RULE_expArray = 20
    RULE_arrayElements = 21
    RULE_expCall = 22
    RULE_arguments = 23
    RULE_unaryLogicalOperator = 24
    RULE_unaryArithmeticOperator = 25
    RULE_arithmeticOperatorExp = 26
    RULE_arithmeticOperatorMul = 27
    RULE_arithmeticOperatorAdd = 28
    RULE_relationalOperator = 29
    RULE_betweenOperator = 30

    ruleNames =  [ "styleSheet", "variable", "variableDef", "variableControl", 
                   "metadata", "stylingRuleName", "stylingRuleList", "stylingRule", 
                   "selector", "tuple", "expression", "expInstance", "lhValue", 
                   "propertyAssignment", "propertyAssignmentList", "propertyAssignmentInferred", 
                   "propertyAssignmentInferredList", "idOrConstant", "expConstant", 
                   "expString", "expArray", "arrayElements", "expCall", 
                   "arguments", "unaryLogicalOperator", "unaryArithmeticOperator", 
                   "arithmeticOperatorExp", "arithmeticOperatorMul", "arithmeticOperatorAdd", 
                   "relationalOperator", "betweenOperator" ]

    EOF = Token.EOF
    LCBR=1
    RCBR=2
    DOT=3
    SEMI=4
    LSBR=5
    RSBR=6
    LPAR=7
    RPAR=8
    COMMA=9
    EQ=10
    NEQ=11
    LT=12
    LTEQ=13
    GT=14
    GTEQ=15
    IN=16
    NOT=17
    IS=18
    LIKE=19
    BETWEEN=20
    NULL=21
    TRUE=22
    FALSE=23
    QUESTION=24
    COLON=25
    AND=26
    OR=27
    MUL=28
    DIV=29
    IDIV=30
    MOD=31
    POW=32
    MINUS=33
    PLUS=34
    UNIT=35
    HEX_LITERAL=36
    NUMERIC_LITERAL=37
    CHARACTER_LITERAL=38
    IDENTIFIER=39
    AT_SIGN=40
    COMMENT=41
    LINE_COMMENT=42
    WS=43

    def __init__(self, input:TokenStream, output:TextIO = sys.stdout):
        super().__init__(input, output)
        self.checkVersion("4.13.2")
        self._interp = ParserATNSimulator(self, self.atn, self.decisionsToDFA, self.sharedContextCache)
        self._predicates = None




    class StyleSheetContext(ParserRuleContext):
        __slots__ = 'parser'

        def __init__(self, parser, parent:ParserRuleContext=None, invokingState:int=-1):
            super().__init__(parent, invokingState)
            self.parser = parser

        def metadata(self, i:int=None):
            if i is None:
                return self.getTypedRuleContexts(CartoSymCSSGrammar.MetadataContext)
            else:
                return self.getTypedRuleContext(CartoSymCSSGrammar.MetadataContext,i)


        def variableDef(self, i:int=None):
            if i is None:
                return self.getTypedRuleContexts(CartoSymCSSGrammar.VariableDefContext)
            else:
                return self.getTypedRuleContext(CartoSymCSSGrammar.VariableDefContext,i)


        def variableControl(self, i:int=None):
            if i is None:
                return self.getTypedRuleContexts(CartoSymCSSGrammar.VariableControlContext)
            else:
                return self.getTypedRuleContext(CartoSymCSSGrammar.VariableControlContext,i)


        def stylingRuleList(self):
            return self.getTypedRuleContext(CartoSymCSSGrammar.StylingRuleListContext,0)


        def getRuleIndex(self):
            return CartoSymCSSGrammar.RULE_styleSheet

        def enterRule(self, listener:ParseTreeListener):
            if hasattr( listener, "enterStyleSheet" ):
                listener.enterStyleSheet(self)

        def exitRule(self, listener:ParseTreeListener):
            if hasattr( listener, "exitStyleSheet" ):
                listener.exitStyleSheet(self)




    def styleSheet(self):

        localctx = CartoSymCSSGrammar.StyleSheetContext(self, self._ctx, self.state)
        self.enterRule(localctx, 0, self.RULE_styleSheet)
        self._la = 0 # Token type
        try:
            self.enterOuterAlt(localctx, 1)
            self.state = 65
            self._errHandler.sync(self)
            _la = self._input.LA(1)
            while _la==3:
                self.state = 62
                self.metadata()
                self.state = 67
                self._errHandler.sync(self)
                _la = self._input.LA(1)

            self.state = 72
            self._errHandler.sync(self)
            _la = self._input.LA(1)
            while _la==40:
                self.state = 70
                self._errHandler.sync(self)
                la_ = self._interp.adaptivePredict(self._input,1,self._ctx)
                if la_ == 1:
                    self.state = 68
                    self.variableDef()
                    pass

                elif la_ == 2:
                    self.state = 69
                    self.variableControl()
                    pass


                self.state = 74
                self._errHandler.sync(self)
                _la = self._input.LA(1)

            self.state = 76
            self._errHandler.sync(self)
            _la = self._input.LA(1)
            if (((_la) & ~0x3f) == 0 and ((1 << _la) & 549755813922) != 0):
                self.state = 75
                self.stylingRuleList(0)


        except RecognitionException as re:
            localctx.exception = re
            self._errHandler.reportError(self, re)
            self._errHandler.recover(self, re)
        finally:
            self.exitRule()
        return localctx


    class VariableContext(ParserRuleContext):
        __slots__ = 'parser'

        def __init__(self, parser, parent:ParserRuleContext=None, invokingState:int=-1):
            super().__init__(parent, invokingState)
            self.parser = parser

        def AT_SIGN(self):
            return self.getToken(CartoSymCSSGrammar.AT_SIGN, 0)

        def IDENTIFIER(self):
            return self.getToken(CartoSymCSSGrammar.IDENTIFIER, 0)

        def getRuleIndex(self):
            return CartoSymCSSGrammar.RULE_variable

        def enterRule(self, listener:ParseTreeListener):
            if hasattr( listener, "enterVariable" ):
                listener.enterVariable(self)

        def exitRule(self, listener:ParseTreeListener):
            if hasattr( listener, "exitVariable" ):
                listener.exitVariable(self)




    def variable(self):

        localctx = CartoSymCSSGrammar.VariableContext(self, self._ctx, self.state)
        self.enterRule(localctx, 2, self.RULE_variable)
        try:
            self.enterOuterAlt(localctx, 1)
            self.state = 78
            self.match(CartoSymCSSGrammar.AT_SIGN)
            self.state = 79
            self.match(CartoSymCSSGrammar.IDENTIFIER)
        except RecognitionException as re:
            localctx.exception = re
            self._errHandler.reportError(self, re)
            self._errHandler.recover(self, re)
        finally:
            self.exitRule()
        return localctx


    class VariableDefContext(ParserRuleContext):
        __slots__ = 'parser'

        def __init__(self, parser, parent:ParserRuleContext=None, invokingState:int=-1):
            super().__init__(parent, invokingState)
            self.parser = parser

        def variable(self):
            return self.getTypedRuleContext(CartoSymCSSGrammar.VariableContext,0)


        def EQ(self):
            return self.getToken(CartoSymCSSGrammar.EQ, 0)

        def expression(self):
            return self.getTypedRuleContext(CartoSymCSSGrammar.ExpressionContext,0)


        def SEMI(self):
            return self.getToken(CartoSymCSSGrammar.SEMI, 0)

        def getRuleIndex(self):
            return CartoSymCSSGrammar.RULE_variableDef

        def enterRule(self, listener:ParseTreeListener):
            if hasattr( listener, "enterVariableDef" ):
                listener.enterVariableDef(self)

        def exitRule(self, listener:ParseTreeListener):
            if hasattr( listener, "exitVariableDef" ):
                listener.exitVariableDef(self)




    def variableDef(self):

        localctx = CartoSymCSSGrammar.VariableDefContext(self, self._ctx, self.state)
        self.enterRule(localctx, 4, self.RULE_variableDef)
        try:
            self.enterOuterAlt(localctx, 1)
            self.state = 81
            self.variable()
            self.state = 82
            self.match(CartoSymCSSGrammar.EQ)
            self.state = 83
            self.expression(0)
            self.state = 84
            self.match(CartoSymCSSGrammar.SEMI)
        except RecognitionException as re:
            localctx.exception = re
            self._errHandler.reportError(self, re)
            self._errHandler.recover(self, re)
        finally:
            self.exitRule()
        return localctx


    class VariableControlContext(ParserRuleContext):
        __slots__ = 'parser'

        def __init__(self, parser, parent:ParserRuleContext=None, invokingState:int=-1):
            super().__init__(parent, invokingState)
            self.parser = parser

        def variable(self):
            return self.getTypedRuleContext(CartoSymCSSGrammar.VariableContext,0)


        def LCBR(self):
            return self.getToken(CartoSymCSSGrammar.LCBR, 0)

        def RCBR(self):
            return self.getToken(CartoSymCSSGrammar.RCBR, 0)

        def SEMI(self, i:int=None):
            if i is None:
                return self.getTokens(CartoSymCSSGrammar.SEMI)
            else:
                return self.getToken(CartoSymCSSGrammar.SEMI, i)

        def propertyAssignmentList(self):
            return self.getTypedRuleContext(CartoSymCSSGrammar.PropertyAssignmentListContext,0)


        def getRuleIndex(self):
            return CartoSymCSSGrammar.RULE_variableControl

        def enterRule(self, listener:ParseTreeListener):
            if hasattr( listener, "enterVariableControl" ):
                listener.enterVariableControl(self)

        def exitRule(self, listener:ParseTreeListener):
            if hasattr( listener, "exitVariableControl" ):
                listener.exitVariableControl(self)




    def variableControl(self):

        localctx = CartoSymCSSGrammar.VariableControlContext(self, self._ctx, self.state)
        self.enterRule(localctx, 6, self.RULE_variableControl)
        self._la = 0 # Token type
        try:
            self.enterOuterAlt(localctx, 1)
            self.state = 86
            self.variable()
            self.state = 87
            self.match(CartoSymCSSGrammar.LCBR)
            self.state = 89
            self._errHandler.sync(self)
            _la = self._input.LA(1)
            if _la==39:
                self.state = 88
                self.propertyAssignmentList(0)


            self.state = 92
            self._errHandler.sync(self)
            _la = self._input.LA(1)
            if _la==4:
                self.state = 91
                self.match(CartoSymCSSGrammar.SEMI)


            self.state = 94
            self.match(CartoSymCSSGrammar.RCBR)
            self.state = 95
            self.match(CartoSymCSSGrammar.SEMI)
        except RecognitionException as re:
            localctx.exception = re
            self._errHandler.reportError(self, re)
            self._errHandler.recover(self, re)
        finally:
            self.exitRule()
        return localctx


    class MetadataContext(ParserRuleContext):
        __slots__ = 'parser'

        def __init__(self, parser, parent:ParserRuleContext=None, invokingState:int=-1):
            super().__init__(parent, invokingState)
            self.parser = parser

        def DOT(self):
            return self.getToken(CartoSymCSSGrammar.DOT, 0)

        def IDENTIFIER(self):
            return self.getToken(CartoSymCSSGrammar.IDENTIFIER, 0)

        def CHARACTER_LITERAL(self):
            return self.getToken(CartoSymCSSGrammar.CHARACTER_LITERAL, 0)

        def getRuleIndex(self):
            return CartoSymCSSGrammar.RULE_metadata

        def enterRule(self, listener:ParseTreeListener):
            if hasattr( listener, "enterMetadata" ):
                listener.enterMetadata(self)

        def exitRule(self, listener:ParseTreeListener):
            if hasattr( listener, "exitMetadata" ):
                listener.exitMetadata(self)




    def metadata(self):

        localctx = CartoSymCSSGrammar.MetadataContext(self, self._ctx, self.state)
        self.enterRule(localctx, 8, self.RULE_metadata)
        try:
            self.enterOuterAlt(localctx, 1)
            self.state = 97
            self.match(CartoSymCSSGrammar.DOT)
            self.state = 98
            self.match(CartoSymCSSGrammar.IDENTIFIER)
            self.state = 99
            self.match(CartoSymCSSGrammar.CHARACTER_LITERAL)
        except RecognitionException as re:
            localctx.exception = re
            self._errHandler.reportError(self, re)
            self._errHandler.recover(self, re)
        finally:
            self.exitRule()
        return localctx


    class StylingRuleNameContext(ParserRuleContext):
        __slots__ = 'parser'

        def __init__(self, parser, parent:ParserRuleContext=None, invokingState:int=-1):
            super().__init__(parent, invokingState)
            self.parser = parser

        def DOT(self):
            return self.getToken(CartoSymCSSGrammar.DOT, 0)

        def IDENTIFIER(self):
            return self.getToken(CartoSymCSSGrammar.IDENTIFIER, 0)

        def CHARACTER_LITERAL(self):
            return self.getToken(CartoSymCSSGrammar.CHARACTER_LITERAL, 0)

        def getRuleIndex(self):
            return CartoSymCSSGrammar.RULE_stylingRuleName

        def enterRule(self, listener:ParseTreeListener):
            if hasattr( listener, "enterStylingRuleName" ):
                listener.enterStylingRuleName(self)

        def exitRule(self, listener:ParseTreeListener):
            if hasattr( listener, "exitStylingRuleName" ):
                listener.exitStylingRuleName(self)




    def stylingRuleName(self):

        localctx = CartoSymCSSGrammar.StylingRuleNameContext(self, self._ctx, self.state)
        self.enterRule(localctx, 10, self.RULE_stylingRuleName)
        try:
            self.enterOuterAlt(localctx, 1)
            self.state = 101
            self.match(CartoSymCSSGrammar.DOT)
            self.state = 102
            self.match(CartoSymCSSGrammar.IDENTIFIER)
            self.state = 103
            self.match(CartoSymCSSGrammar.CHARACTER_LITERAL)
        except RecognitionException as re:
            localctx.exception = re
            self._errHandler.reportError(self, re)
            self._errHandler.recover(self, re)
        finally:
            self.exitRule()
        return localctx


    class StylingRuleListContext(ParserRuleContext):
        __slots__ = 'parser'

        def __init__(self, parser, parent:ParserRuleContext=None, invokingState:int=-1):
            super().__init__(parent, invokingState)
            self.parser = parser

        def stylingRule(self):
            return self.getTypedRuleContext(CartoSymCSSGrammar.StylingRuleContext,0)


        def stylingRuleList(self):
            return self.getTypedRuleContext(CartoSymCSSGrammar.StylingRuleListContext,0)


        def getRuleIndex(self):
            return CartoSymCSSGrammar.RULE_stylingRuleList

        def enterRule(self, listener:ParseTreeListener):
            if hasattr( listener, "enterStylingRuleList" ):
                listener.enterStylingRuleList(self)

        def exitRule(self, listener:ParseTreeListener):
            if hasattr( listener, "exitStylingRuleList" ):
                listener.exitStylingRuleList(self)



    def stylingRuleList(self, _p:int=0):
        _parentctx = self._ctx
        _parentState = self.state
        localctx = CartoSymCSSGrammar.StylingRuleListContext(self, self._ctx, _parentState)
        _prevctx = localctx
        _startState = 12
        self.enterRecursionRule(localctx, 12, self.RULE_stylingRuleList, _p)
        try:
            self.enterOuterAlt(localctx, 1)
            self.state = 106
            self.stylingRule()
            self._ctx.stop = self._input.LT(-1)
            self.state = 112
            self._errHandler.sync(self)
            _alt = self._interp.adaptivePredict(self._input,6,self._ctx)
            while _alt!=2 and _alt!=ATN.INVALID_ALT_NUMBER:
                if _alt==1:
                    if self._parseListeners is not None:
                        self.triggerExitRuleEvent()
                    _prevctx = localctx
                    localctx = CartoSymCSSGrammar.StylingRuleListContext(self, _parentctx, _parentState)
                    self.pushNewRecursionContext(localctx, _startState, self.RULE_stylingRuleList)
                    self.state = 108
                    if not self.precpred(self._ctx, 1):
                        from antlr4.error.Errors import FailedPredicateException
                        raise FailedPredicateException(self, "self.precpred(self._ctx, 1)")
                    self.state = 109
                    self.stylingRule() 
                self.state = 114
                self._errHandler.sync(self)
                _alt = self._interp.adaptivePredict(self._input,6,self._ctx)

        except RecognitionException as re:
            localctx.exception = re
            self._errHandler.reportError(self, re)
            self._errHandler.recover(self, re)
        finally:
            self.unrollRecursionContexts(_parentctx)
        return localctx


    class StylingRuleContext(ParserRuleContext):
        __slots__ = 'parser'

        def __init__(self, parser, parent:ParserRuleContext=None, invokingState:int=-1):
            super().__init__(parent, invokingState)
            self.parser = parser

        def LCBR(self):
            return self.getToken(CartoSymCSSGrammar.LCBR, 0)

        def RCBR(self):
            return self.getToken(CartoSymCSSGrammar.RCBR, 0)

        def selector(self, i:int=None):
            if i is None:
                return self.getTypedRuleContexts(CartoSymCSSGrammar.SelectorContext)
            else:
                return self.getTypedRuleContext(CartoSymCSSGrammar.SelectorContext,i)


        def stylingRuleName(self):
            return self.getTypedRuleContext(CartoSymCSSGrammar.StylingRuleNameContext,0)


        def propertyAssignmentList(self):
            return self.getTypedRuleContext(CartoSymCSSGrammar.PropertyAssignmentListContext,0)


        def SEMI(self):
            return self.getToken(CartoSymCSSGrammar.SEMI, 0)

        def stylingRuleList(self):
            return self.getTypedRuleContext(CartoSymCSSGrammar.StylingRuleListContext,0)


        def getRuleIndex(self):
            return CartoSymCSSGrammar.RULE_stylingRule

        def enterRule(self, listener:ParseTreeListener):
            if hasattr( listener, "enterStylingRule" ):
                listener.enterStylingRule(self)

        def exitRule(self, listener:ParseTreeListener):
            if hasattr( listener, "exitStylingRule" ):
                listener.exitStylingRule(self)




    def stylingRule(self):

        localctx = CartoSymCSSGrammar.StylingRuleContext(self, self._ctx, self.state)
        self.enterRule(localctx, 14, self.RULE_stylingRule)
        self._la = 0 # Token type
        try:
            self.enterOuterAlt(localctx, 1)
            self.state = 118
            self._errHandler.sync(self)
            _la = self._input.LA(1)
            while _la==5 or _la==39:
                self.state = 115
                self.selector()
                self.state = 120
                self._errHandler.sync(self)
                _la = self._input.LA(1)

            self.state = 121
            self.match(CartoSymCSSGrammar.LCBR)
            self.state = 123
            self._errHandler.sync(self)
            _la = self._input.LA(1)
            if _la==3:
                self.state = 122
                self.stylingRuleName()


            self.state = 128
            self._errHandler.sync(self)
            la_ = self._interp.adaptivePredict(self._input,9,self._ctx)
            if la_ == 1:
                self.state = 125
                self.propertyAssignmentList(0)
                self.state = 126
                self.match(CartoSymCSSGrammar.SEMI)


            self.state = 131
            self._errHandler.sync(self)
            _la = self._input.LA(1)
            if (((_la) & ~0x3f) == 0 and ((1 << _la) & 549755813922) != 0):
                self.state = 130
                self.stylingRuleList(0)


            self.state = 133
            self.match(CartoSymCSSGrammar.RCBR)
        except RecognitionException as re:
            localctx.exception = re
            self._errHandler.reportError(self, re)
            self._errHandler.recover(self, re)
        finally:
            self.exitRule()
        return localctx


    class SelectorContext(ParserRuleContext):
        __slots__ = 'parser'

        def __init__(self, parser, parent:ParserRuleContext=None, invokingState:int=-1):
            super().__init__(parent, invokingState)
            self.parser = parser

        def IDENTIFIER(self):
            return self.getToken(CartoSymCSSGrammar.IDENTIFIER, 0)

        def LSBR(self):
            return self.getToken(CartoSymCSSGrammar.LSBR, 0)

        def expression(self):
            return self.getTypedRuleContext(CartoSymCSSGrammar.ExpressionContext,0)


        def RSBR(self):
            return self.getToken(CartoSymCSSGrammar.RSBR, 0)

        def getRuleIndex(self):
            return CartoSymCSSGrammar.RULE_selector

        def enterRule(self, listener:ParseTreeListener):
            if hasattr( listener, "enterSelector" ):
                listener.enterSelector(self)

        def exitRule(self, listener:ParseTreeListener):
            if hasattr( listener, "exitSelector" ):
                listener.exitSelector(self)




    def selector(self):

        localctx = CartoSymCSSGrammar.SelectorContext(self, self._ctx, self.state)
        self.enterRule(localctx, 16, self.RULE_selector)
        try:
            self.state = 140
            self._errHandler.sync(self)
            token = self._input.LA(1)
            if token in [39]:
                self.enterOuterAlt(localctx, 1)
                self.state = 135
                self.match(CartoSymCSSGrammar.IDENTIFIER)
                pass
            elif token in [5]:
                self.enterOuterAlt(localctx, 2)
                self.state = 136
                self.match(CartoSymCSSGrammar.LSBR)
                self.state = 137
                self.expression(0)
                self.state = 138
                self.match(CartoSymCSSGrammar.RSBR)
                pass
            else:
                raise NoViableAltException(self)

        except RecognitionException as re:
            localctx.exception = re
            self._errHandler.reportError(self, re)
            self._errHandler.recover(self, re)
        finally:
            self.exitRule()
        return localctx


    class TupleContext(ParserRuleContext):
        __slots__ = 'parser'

        def __init__(self, parser, parent:ParserRuleContext=None, invokingState:int=-1):
            super().__init__(parent, invokingState)
            self.parser = parser

        def idOrConstant(self, i:int=None):
            if i is None:
                return self.getTypedRuleContexts(CartoSymCSSGrammar.IdOrConstantContext)
            else:
                return self.getTypedRuleContext(CartoSymCSSGrammar.IdOrConstantContext,i)


        def tuple_(self):
            return self.getTypedRuleContext(CartoSymCSSGrammar.TupleContext,0)


        def getRuleIndex(self):
            return CartoSymCSSGrammar.RULE_tuple

        def enterRule(self, listener:ParseTreeListener):
            if hasattr( listener, "enterTuple" ):
                listener.enterTuple(self)

        def exitRule(self, listener:ParseTreeListener):
            if hasattr( listener, "exitTuple" ):
                listener.exitTuple(self)



    def tuple_(self, _p:int=0):
        _parentctx = self._ctx
        _parentState = self.state
        localctx = CartoSymCSSGrammar.TupleContext(self, self._ctx, _parentState)
        _prevctx = localctx
        _startState = 18
        self.enterRecursionRule(localctx, 18, self.RULE_tuple, _p)
        try:
            self.enterOuterAlt(localctx, 1)
            self.state = 143
            self.idOrConstant()
            self.state = 144
            self.idOrConstant()
            self._ctx.stop = self._input.LT(-1)
            self.state = 150
            self._errHandler.sync(self)
            _alt = self._interp.adaptivePredict(self._input,12,self._ctx)
            while _alt!=2 and _alt!=ATN.INVALID_ALT_NUMBER:
                if _alt==1:
                    if self._parseListeners is not None:
                        self.triggerExitRuleEvent()
                    _prevctx = localctx
                    localctx = CartoSymCSSGrammar.TupleContext(self, _parentctx, _parentState)
                    self.pushNewRecursionContext(localctx, _startState, self.RULE_tuple)
                    self.state = 146
                    if not self.precpred(self._ctx, 1):
                        from antlr4.error.Errors import FailedPredicateException
                        raise FailedPredicateException(self, "self.precpred(self._ctx, 1)")
                    self.state = 147
                    self.idOrConstant() 
                self.state = 152
                self._errHandler.sync(self)
                _alt = self._interp.adaptivePredict(self._input,12,self._ctx)

        except RecognitionException as re:
            localctx.exception = re
            self._errHandler.reportError(self, re)
            self._errHandler.recover(self, re)
        finally:
            self.unrollRecursionContexts(_parentctx)
        return localctx


    class ExpressionContext(ParserRuleContext):
        __slots__ = 'parser'

        def __init__(self, parser, parent:ParserRuleContext=None, invokingState:int=-1):
            super().__init__(parent, invokingState)
            self.parser = parser


        def getRuleIndex(self):
            return CartoSymCSSGrammar.RULE_expression

     
        def copyFrom(self, ctx:ParserRuleContext):
            super().copyFrom(ctx)


    class MulExprContext(ExpressionContext):

        def __init__(self, parser, ctx:ParserRuleContext): # actually a CartoSymCSSGrammar.ExpressionContext
            super().__init__(parser)
            self.copyFrom(ctx)

        def expression(self, i:int=None):
            if i is None:
                return self.getTypedRuleContexts(CartoSymCSSGrammar.ExpressionContext)
            else:
                return self.getTypedRuleContext(CartoSymCSSGrammar.ExpressionContext,i)

        def arithmeticOperatorMul(self):
            return self.getTypedRuleContext(CartoSymCSSGrammar.ArithmeticOperatorMulContext,0)


        def enterRule(self, listener:ParseTreeListener):
            if hasattr( listener, "enterMulExpr" ):
                listener.enterMulExpr(self)

        def exitRule(self, listener:ParseTreeListener):
            if hasattr( listener, "exitMulExpr" ):
                listener.exitMulExpr(self)


    class StringExprContext(ExpressionContext):

        def __init__(self, parser, ctx:ParserRuleContext): # actually a CartoSymCSSGrammar.ExpressionContext
            super().__init__(parser)
            self.copyFrom(ctx)

        def expString(self):
            return self.getTypedRuleContext(CartoSymCSSGrammar.ExpStringContext,0)


        def enterRule(self, listener:ParseTreeListener):
            if hasattr( listener, "enterStringExpr" ):
                listener.enterStringExpr(self)

        def exitRule(self, listener:ParseTreeListener):
            if hasattr( listener, "exitStringExpr" ):
                listener.exitStringExpr(self)


    class InstanceExprContext(ExpressionContext):

        def __init__(self, parser, ctx:ParserRuleContext): # actually a CartoSymCSSGrammar.ExpressionContext
            super().__init__(parser)
            self.copyFrom(ctx)

        def expInstance(self):
            return self.getTypedRuleContext(CartoSymCSSGrammar.ExpInstanceContext,0)


        def enterRule(self, listener:ParseTreeListener):
            if hasattr( listener, "enterInstanceExpr" ):
                listener.enterInstanceExpr(self)

        def exitRule(self, listener:ParseTreeListener):
            if hasattr( listener, "exitInstanceExpr" ):
                listener.exitInstanceExpr(self)


    class BetweenExprContext(ExpressionContext):

        def __init__(self, parser, ctx:ParserRuleContext): # actually a CartoSymCSSGrammar.ExpressionContext
            super().__init__(parser)
            self.copyFrom(ctx)

        def expression(self, i:int=None):
            if i is None:
                return self.getTypedRuleContexts(CartoSymCSSGrammar.ExpressionContext)
            else:
                return self.getTypedRuleContext(CartoSymCSSGrammar.ExpressionContext,i)

        def betweenOperator(self):
            return self.getTypedRuleContext(CartoSymCSSGrammar.BetweenOperatorContext,0)

        def AND(self):
            return self.getToken(CartoSymCSSGrammar.AND, 0)

        def enterRule(self, listener:ParseTreeListener):
            if hasattr( listener, "enterBetweenExpr" ):
                listener.enterBetweenExpr(self)

        def exitRule(self, listener:ParseTreeListener):
            if hasattr( listener, "exitBetweenExpr" ):
                listener.exitBetweenExpr(self)


    class PowExprContext(ExpressionContext):

        def __init__(self, parser, ctx:ParserRuleContext): # actually a CartoSymCSSGrammar.ExpressionContext
            super().__init__(parser)
            self.copyFrom(ctx)

        def expression(self, i:int=None):
            if i is None:
                return self.getTypedRuleContexts(CartoSymCSSGrammar.ExpressionContext)
            else:
                return self.getTypedRuleContext(CartoSymCSSGrammar.ExpressionContext,i)

        def arithmeticOperatorExp(self):
            return self.getTypedRuleContext(CartoSymCSSGrammar.ArithmeticOperatorExpContext,0)


        def enterRule(self, listener:ParseTreeListener):
            if hasattr( listener, "enterPowExpr" ):
                listener.enterPowExpr(self)

        def exitRule(self, listener:ParseTreeListener):
            if hasattr( listener, "exitPowExpr" ):
                listener.exitPowExpr(self)


    class AddExprContext(ExpressionContext):

        def __init__(self, parser, ctx:ParserRuleContext): # actually a CartoSymCSSGrammar.ExpressionContext
            super().__init__(parser)
            self.copyFrom(ctx)

        def expression(self, i:int=None):
            if i is None:
                return self.getTypedRuleContexts(CartoSymCSSGrammar.ExpressionContext)
            else:
                return self.getTypedRuleContext(CartoSymCSSGrammar.ExpressionContext,i)

        def arithmeticOperatorAdd(self):
            return self.getTypedRuleContext(CartoSymCSSGrammar.ArithmeticOperatorAddContext,0)


        def enterRule(self, listener:ParseTreeListener):
            if hasattr( listener, "enterAddExpr" ):
                listener.enterAddExpr(self)

        def exitRule(self, listener:ParseTreeListener):
            if hasattr( listener, "exitAddExpr" ):
                listener.exitAddExpr(self)


    class RelationalExprContext(ExpressionContext):

        def __init__(self, parser, ctx:ParserRuleContext): # actually a CartoSymCSSGrammar.ExpressionContext
            super().__init__(parser)
            self.copyFrom(ctx)

        def expression(self, i:int=None):
            if i is None:
                return self.getTypedRuleContexts(CartoSymCSSGrammar.ExpressionContext)
            else:
                return self.getTypedRuleContext(CartoSymCSSGrammar.ExpressionContext,i)

        def relationalOperator(self):
            return self.getTypedRuleContext(CartoSymCSSGrammar.RelationalOperatorContext,0)


        def enterRule(self, listener:ParseTreeListener):
            if hasattr( listener, "enterRelationalExpr" ):
                listener.enterRelationalExpr(self)

        def exitRule(self, listener:ParseTreeListener):
            if hasattr( listener, "exitRelationalExpr" ):
                listener.exitRelationalExpr(self)


    class ConditionalExprContext(ExpressionContext):

        def __init__(self, parser, ctx:ParserRuleContext): # actually a CartoSymCSSGrammar.ExpressionContext
            super().__init__(parser)
            self.copyFrom(ctx)

        def expression(self, i:int=None):
            if i is None:
                return self.getTypedRuleContexts(CartoSymCSSGrammar.ExpressionContext)
            else:
                return self.getTypedRuleContext(CartoSymCSSGrammar.ExpressionContext,i)

        def QUESTION(self):
            return self.getToken(CartoSymCSSGrammar.QUESTION, 0)
        def COLON(self):
            return self.getToken(CartoSymCSSGrammar.COLON, 0)

        def enterRule(self, listener:ParseTreeListener):
            if hasattr( listener, "enterConditionalExpr" ):
                listener.enterConditionalExpr(self)

        def exitRule(self, listener:ParseTreeListener):
            if hasattr( listener, "exitConditionalExpr" ):
                listener.exitConditionalExpr(self)


    class TupleExprContext(ExpressionContext):

        def __init__(self, parser, ctx:ParserRuleContext): # actually a CartoSymCSSGrammar.ExpressionContext
            super().__init__(parser)
            self.copyFrom(ctx)

        def tuple_(self):
            return self.getTypedRuleContext(CartoSymCSSGrammar.TupleContext,0)


        def enterRule(self, listener:ParseTreeListener):
            if hasattr( listener, "enterTupleExpr" ):
                listener.enterTupleExpr(self)

        def exitRule(self, listener:ParseTreeListener):
            if hasattr( listener, "exitTupleExpr" ):
                listener.exitTupleExpr(self)


    class IndexExprContext(ExpressionContext):

        def __init__(self, parser, ctx:ParserRuleContext): # actually a CartoSymCSSGrammar.ExpressionContext
            super().__init__(parser)
            self.copyFrom(ctx)

        def expression(self):
            return self.getTypedRuleContext(CartoSymCSSGrammar.ExpressionContext,0)

        def LSBR(self):
            return self.getToken(CartoSymCSSGrammar.LSBR, 0)
        def expConstant(self):
            return self.getTypedRuleContext(CartoSymCSSGrammar.ExpConstantContext,0)

        def RSBR(self):
            return self.getToken(CartoSymCSSGrammar.RSBR, 0)

        def enterRule(self, listener:ParseTreeListener):
            if hasattr( listener, "enterIndexExpr" ):
                listener.enterIndexExpr(self)

        def exitRule(self, listener:ParseTreeListener):
            if hasattr( listener, "exitIndexExpr" ):
                listener.exitIndexExpr(self)


    class ArrayExprContext(ExpressionContext):

        def __init__(self, parser, ctx:ParserRuleContext): # actually a CartoSymCSSGrammar.ExpressionContext
            super().__init__(parser)
            self.copyFrom(ctx)

        def expArray(self):
            return self.getTypedRuleContext(CartoSymCSSGrammar.ExpArrayContext,0)


        def enterRule(self, listener:ParseTreeListener):
            if hasattr( listener, "enterArrayExpr" ):
                listener.enterArrayExpr(self)

        def exitRule(self, listener:ParseTreeListener):
            if hasattr( listener, "exitArrayExpr" ):
                listener.exitArrayExpr(self)


    class PrimaryExprContext(ExpressionContext):

        def __init__(self, parser, ctx:ParserRuleContext): # actually a CartoSymCSSGrammar.ExpressionContext
            super().__init__(parser)
            self.copyFrom(ctx)

        def idOrConstant(self):
            return self.getTypedRuleContext(CartoSymCSSGrammar.IdOrConstantContext,0)


        def enterRule(self, listener:ParseTreeListener):
            if hasattr( listener, "enterPrimaryExpr" ):
                listener.enterPrimaryExpr(self)

        def exitRule(self, listener:ParseTreeListener):
            if hasattr( listener, "exitPrimaryExpr" ):
                listener.exitPrimaryExpr(self)


    class CallExprContext(ExpressionContext):

        def __init__(self, parser, ctx:ParserRuleContext): # actually a CartoSymCSSGrammar.ExpressionContext
            super().__init__(parser)
            self.copyFrom(ctx)

        def expCall(self):
            return self.getTypedRuleContext(CartoSymCSSGrammar.ExpCallContext,0)


        def enterRule(self, listener:ParseTreeListener):
            if hasattr( listener, "enterCallExpr" ):
                listener.enterCallExpr(self)

        def exitRule(self, listener:ParseTreeListener):
            if hasattr( listener, "exitCallExpr" ):
                listener.exitCallExpr(self)


    class VariableExprContext(ExpressionContext):

        def __init__(self, parser, ctx:ParserRuleContext): # actually a CartoSymCSSGrammar.ExpressionContext
            super().__init__(parser)
            self.copyFrom(ctx)

        def variable(self):
            return self.getTypedRuleContext(CartoSymCSSGrammar.VariableContext,0)


        def enterRule(self, listener:ParseTreeListener):
            if hasattr( listener, "enterVariableExpr" ):
                listener.enterVariableExpr(self)

        def exitRule(self, listener:ParseTreeListener):
            if hasattr( listener, "exitVariableExpr" ):
                listener.exitVariableExpr(self)


    class ParenExprContext(ExpressionContext):

        def __init__(self, parser, ctx:ParserRuleContext): # actually a CartoSymCSSGrammar.ExpressionContext
            super().__init__(parser)
            self.copyFrom(ctx)

        def LPAR(self):
            return self.getToken(CartoSymCSSGrammar.LPAR, 0)
        def expression(self):
            return self.getTypedRuleContext(CartoSymCSSGrammar.ExpressionContext,0)

        def RPAR(self):
            return self.getToken(CartoSymCSSGrammar.RPAR, 0)

        def enterRule(self, listener:ParseTreeListener):
            if hasattr( listener, "enterParenExpr" ):
                listener.enterParenExpr(self)

        def exitRule(self, listener:ParseTreeListener):
            if hasattr( listener, "exitParenExpr" ):
                listener.exitParenExpr(self)


    class UnaryLogicalExprContext(ExpressionContext):

        def __init__(self, parser, ctx:ParserRuleContext): # actually a CartoSymCSSGrammar.ExpressionContext
            super().__init__(parser)
            self.copyFrom(ctx)

        def unaryLogicalOperator(self):
            return self.getTypedRuleContext(CartoSymCSSGrammar.UnaryLogicalOperatorContext,0)

        def expression(self):
            return self.getTypedRuleContext(CartoSymCSSGrammar.ExpressionContext,0)


        def enterRule(self, listener:ParseTreeListener):
            if hasattr( listener, "enterUnaryLogicalExpr" ):
                listener.enterUnaryLogicalExpr(self)

        def exitRule(self, listener:ParseTreeListener):
            if hasattr( listener, "exitUnaryLogicalExpr" ):
                listener.exitUnaryLogicalExpr(self)


    class MemberAccessExprContext(ExpressionContext):

        def __init__(self, parser, ctx:ParserRuleContext): # actually a CartoSymCSSGrammar.ExpressionContext
            super().__init__(parser)
            self.copyFrom(ctx)

        def expression(self):
            return self.getTypedRuleContext(CartoSymCSSGrammar.ExpressionContext,0)

        def DOT(self):
            return self.getToken(CartoSymCSSGrammar.DOT, 0)
        def IDENTIFIER(self):
            return self.getToken(CartoSymCSSGrammar.IDENTIFIER, 0)

        def enterRule(self, listener:ParseTreeListener):
            if hasattr( listener, "enterMemberAccessExpr" ):
                listener.enterMemberAccessExpr(self)

        def exitRule(self, listener:ParseTreeListener):
            if hasattr( listener, "exitMemberAccessExpr" ):
                listener.exitMemberAccessExpr(self)


    class UnaryArithExprContext(ExpressionContext):

        def __init__(self, parser, ctx:ParserRuleContext): # actually a CartoSymCSSGrammar.ExpressionContext
            super().__init__(parser)
            self.copyFrom(ctx)

        def unaryArithmeticOperator(self):
            return self.getTypedRuleContext(CartoSymCSSGrammar.UnaryArithmeticOperatorContext,0)

        def expression(self):
            return self.getTypedRuleContext(CartoSymCSSGrammar.ExpressionContext,0)


        def enterRule(self, listener:ParseTreeListener):
            if hasattr( listener, "enterUnaryArithExpr" ):
                listener.enterUnaryArithExpr(self)

        def exitRule(self, listener:ParseTreeListener):
            if hasattr( listener, "exitUnaryArithExpr" ):
                listener.exitUnaryArithExpr(self)


    class LogicalExprContext(ExpressionContext):

        def __init__(self, parser, ctx:ParserRuleContext): # actually a CartoSymCSSGrammar.ExpressionContext
            super().__init__(parser)
            self.copyFrom(ctx)

        def expression(self, i:int=None):
            if i is None:
                return self.getTypedRuleContexts(CartoSymCSSGrammar.ExpressionContext)
            else:
                return self.getTypedRuleContext(CartoSymCSSGrammar.ExpressionContext,i)

        def AND(self):
            return self.getToken(CartoSymCSSGrammar.AND, 0)
        def OR(self):
            return self.getToken(CartoSymCSSGrammar.OR, 0)

        def enterRule(self, listener:ParseTreeListener):
            if hasattr( listener, "enterLogicalExpr" ):
                listener.enterLogicalExpr(self)

        def exitRule(self, listener:ParseTreeListener):
            if hasattr( listener, "exitLogicalExpr" ):
                listener.exitLogicalExpr(self)



    def expression(self, _p:int=0):
        _parentctx = self._ctx
        _parentState = self.state
        localctx = CartoSymCSSGrammar.ExpressionContext(self, self._ctx, _parentState)
        _prevctx = localctx
        _startState = 20
        self.enterRecursionRule(localctx, 20, self.RULE_expression, _p)
        try:
            self.enterOuterAlt(localctx, 1)
            self.state = 171
            self._errHandler.sync(self)
            la_ = self._interp.adaptivePredict(self._input,13,self._ctx)
            if la_ == 1:
                localctx = CartoSymCSSGrammar.PrimaryExprContext(self, localctx)
                self._ctx = localctx
                _prevctx = localctx

                self.state = 154
                self.idOrConstant()
                pass

            elif la_ == 2:
                localctx = CartoSymCSSGrammar.StringExprContext(self, localctx)
                self._ctx = localctx
                _prevctx = localctx
                self.state = 155
                self.expString()
                pass

            elif la_ == 3:
                localctx = CartoSymCSSGrammar.CallExprContext(self, localctx)
                self._ctx = localctx
                _prevctx = localctx
                self.state = 156
                self.expCall()
                pass

            elif la_ == 4:
                localctx = CartoSymCSSGrammar.ArrayExprContext(self, localctx)
                self._ctx = localctx
                _prevctx = localctx
                self.state = 157
                self.expArray()
                pass

            elif la_ == 5:
                localctx = CartoSymCSSGrammar.InstanceExprContext(self, localctx)
                self._ctx = localctx
                _prevctx = localctx
                self.state = 158
                self.expInstance()
                pass

            elif la_ == 6:
                localctx = CartoSymCSSGrammar.ParenExprContext(self, localctx)
                self._ctx = localctx
                _prevctx = localctx
                self.state = 159
                self.match(CartoSymCSSGrammar.LPAR)
                self.state = 160
                self.expression(0)
                self.state = 161
                self.match(CartoSymCSSGrammar.RPAR)
                pass

            elif la_ == 7:
                localctx = CartoSymCSSGrammar.UnaryArithExprContext(self, localctx)
                self._ctx = localctx
                _prevctx = localctx
                self.state = 163
                self.unaryArithmeticOperator()
                self.state = 164
                self.expression(11)
                pass

            elif la_ == 8:
                localctx = CartoSymCSSGrammar.UnaryLogicalExprContext(self, localctx)
                self._ctx = localctx
                _prevctx = localctx
                self.state = 166
                self.unaryLogicalOperator()
                self.state = 167
                self.expression(6)
                pass

            elif la_ == 9:
                localctx = CartoSymCSSGrammar.TupleExprContext(self, localctx)
                self._ctx = localctx
                _prevctx = localctx
                self.state = 169
                self.tuple_(0)
                pass

            elif la_ == 10:
                localctx = CartoSymCSSGrammar.VariableExprContext(self, localctx)
                self._ctx = localctx
                _prevctx = localctx
                self.state = 170
                self.variable()
                pass


            self._ctx.stop = self._input.LT(-1)
            self.state = 217
            self._errHandler.sync(self)
            _alt = self._interp.adaptivePredict(self._input,15,self._ctx)
            while _alt!=2 and _alt!=ATN.INVALID_ALT_NUMBER:
                if _alt==1:
                    if self._parseListeners is not None:
                        self.triggerExitRuleEvent()
                    _prevctx = localctx
                    self.state = 215
                    self._errHandler.sync(self)
                    la_ = self._interp.adaptivePredict(self._input,14,self._ctx)
                    if la_ == 1:
                        localctx = CartoSymCSSGrammar.PowExprContext(self, CartoSymCSSGrammar.ExpressionContext(self, _parentctx, _parentState))
                        self.pushNewRecursionContext(localctx, _startState, self.RULE_expression)
                        self.state = 173
                        if not self.precpred(self._ctx, 12):
                            from antlr4.error.Errors import FailedPredicateException
                            raise FailedPredicateException(self, "self.precpred(self._ctx, 12)")
                        self.state = 174
                        self.arithmeticOperatorExp()
                        self.state = 175
                        self.expression(13)
                        pass

                    elif la_ == 2:
                        localctx = CartoSymCSSGrammar.MulExprContext(self, CartoSymCSSGrammar.ExpressionContext(self, _parentctx, _parentState))
                        self.pushNewRecursionContext(localctx, _startState, self.RULE_expression)
                        self.state = 177
                        if not self.precpred(self._ctx, 10):
                            from antlr4.error.Errors import FailedPredicateException
                            raise FailedPredicateException(self, "self.precpred(self._ctx, 10)")
                        self.state = 178
                        self.arithmeticOperatorMul()
                        self.state = 179
                        self.expression(11)
                        pass

                    elif la_ == 3:
                        localctx = CartoSymCSSGrammar.AddExprContext(self, CartoSymCSSGrammar.ExpressionContext(self, _parentctx, _parentState))
                        self.pushNewRecursionContext(localctx, _startState, self.RULE_expression)
                        self.state = 181
                        if not self.precpred(self._ctx, 9):
                            from antlr4.error.Errors import FailedPredicateException
                            raise FailedPredicateException(self, "self.precpred(self._ctx, 9)")
                        self.state = 182
                        self.arithmeticOperatorAdd()
                        self.state = 183
                        self.expression(10)
                        pass

                    elif la_ == 4:
                        localctx = CartoSymCSSGrammar.RelationalExprContext(self, CartoSymCSSGrammar.ExpressionContext(self, _parentctx, _parentState))
                        self.pushNewRecursionContext(localctx, _startState, self.RULE_expression)
                        self.state = 185
                        if not self.precpred(self._ctx, 8):
                            from antlr4.error.Errors import FailedPredicateException
                            raise FailedPredicateException(self, "self.precpred(self._ctx, 8)")
                        self.state = 186
                        self.relationalOperator()
                        self.state = 187
                        self.expression(9)
                        pass

                    elif la_ == 5:
                        localctx = CartoSymCSSGrammar.BetweenExprContext(self, CartoSymCSSGrammar.ExpressionContext(self, _parentctx, _parentState))
                        self.pushNewRecursionContext(localctx, _startState, self.RULE_expression)
                        self.state = 189
                        if not self.precpred(self._ctx, 7):
                            from antlr4.error.Errors import FailedPredicateException
                            raise FailedPredicateException(self, "self.precpred(self._ctx, 7)")
                        self.state = 190
                        self.betweenOperator()
                        self.state = 191
                        self.expression(0)
                        self.state = 192
                        self.match(CartoSymCSSGrammar.AND)
                        self.state = 193
                        self.expression(8)
                        pass

                    elif la_ == 6:
                        localctx = CartoSymCSSGrammar.LogicalExprContext(self, CartoSymCSSGrammar.ExpressionContext(self, _parentctx, _parentState))
                        self.pushNewRecursionContext(localctx, _startState, self.RULE_expression)
                        self.state = 195
                        if not self.precpred(self._ctx, 5):
                            from antlr4.error.Errors import FailedPredicateException
                            raise FailedPredicateException(self, "self.precpred(self._ctx, 5)")
                        self.state = 196
                        self.match(CartoSymCSSGrammar.AND)
                        self.state = 197
                        self.expression(6)
                        pass

                    elif la_ == 7:
                        localctx = CartoSymCSSGrammar.LogicalExprContext(self, CartoSymCSSGrammar.ExpressionContext(self, _parentctx, _parentState))
                        self.pushNewRecursionContext(localctx, _startState, self.RULE_expression)
                        self.state = 198
                        if not self.precpred(self._ctx, 4):
                            from antlr4.error.Errors import FailedPredicateException
                            raise FailedPredicateException(self, "self.precpred(self._ctx, 4)")
                        self.state = 199
                        self.match(CartoSymCSSGrammar.OR)
                        self.state = 200
                        self.expression(5)
                        pass

                    elif la_ == 8:
                        localctx = CartoSymCSSGrammar.ConditionalExprContext(self, CartoSymCSSGrammar.ExpressionContext(self, _parentctx, _parentState))
                        self.pushNewRecursionContext(localctx, _startState, self.RULE_expression)
                        self.state = 201
                        if not self.precpred(self._ctx, 3):
                            from antlr4.error.Errors import FailedPredicateException
                            raise FailedPredicateException(self, "self.precpred(self._ctx, 3)")
                        self.state = 202
                        self.match(CartoSymCSSGrammar.QUESTION)
                        self.state = 203
                        self.expression(0)
                        self.state = 204
                        self.match(CartoSymCSSGrammar.COLON)
                        self.state = 205
                        self.expression(3)
                        pass

                    elif la_ == 9:
                        localctx = CartoSymCSSGrammar.MemberAccessExprContext(self, CartoSymCSSGrammar.ExpressionContext(self, _parentctx, _parentState))
                        self.pushNewRecursionContext(localctx, _startState, self.RULE_expression)
                        self.state = 207
                        if not self.precpred(self._ctx, 19):
                            from antlr4.error.Errors import FailedPredicateException
                            raise FailedPredicateException(self, "self.precpred(self._ctx, 19)")
                        self.state = 208
                        self.match(CartoSymCSSGrammar.DOT)
                        self.state = 209
                        self.match(CartoSymCSSGrammar.IDENTIFIER)
                        pass

                    elif la_ == 10:
                        localctx = CartoSymCSSGrammar.IndexExprContext(self, CartoSymCSSGrammar.ExpressionContext(self, _parentctx, _parentState))
                        self.pushNewRecursionContext(localctx, _startState, self.RULE_expression)
                        self.state = 210
                        if not self.precpred(self._ctx, 13):
                            from antlr4.error.Errors import FailedPredicateException
                            raise FailedPredicateException(self, "self.precpred(self._ctx, 13)")
                        self.state = 211
                        self.match(CartoSymCSSGrammar.LSBR)
                        self.state = 212
                        self.expConstant()
                        self.state = 213
                        self.match(CartoSymCSSGrammar.RSBR)
                        pass

             
                self.state = 219
                self._errHandler.sync(self)
                _alt = self._interp.adaptivePredict(self._input,15,self._ctx)

        except RecognitionException as re:
            localctx.exception = re
            self._errHandler.reportError(self, re)
            self._errHandler.recover(self, re)
        finally:
            self.unrollRecursionContexts(_parentctx)
        return localctx


    class ExpInstanceContext(ParserRuleContext):
        __slots__ = 'parser'

        def __init__(self, parser, parent:ParserRuleContext=None, invokingState:int=-1):
            super().__init__(parent, invokingState)
            self.parser = parser

        def LCBR(self):
            return self.getToken(CartoSymCSSGrammar.LCBR, 0)

        def RCBR(self):
            return self.getToken(CartoSymCSSGrammar.RCBR, 0)

        def IDENTIFIER(self):
            return self.getToken(CartoSymCSSGrammar.IDENTIFIER, 0)

        def propertyAssignmentInferredList(self):
            return self.getTypedRuleContext(CartoSymCSSGrammar.PropertyAssignmentInferredListContext,0)


        def SEMI(self):
            return self.getToken(CartoSymCSSGrammar.SEMI, 0)

        def LPAR(self):
            return self.getToken(CartoSymCSSGrammar.LPAR, 0)

        def RPAR(self):
            return self.getToken(CartoSymCSSGrammar.RPAR, 0)

        def getRuleIndex(self):
            return CartoSymCSSGrammar.RULE_expInstance

        def enterRule(self, listener:ParseTreeListener):
            if hasattr( listener, "enterExpInstance" ):
                listener.enterExpInstance(self)

        def exitRule(self, listener:ParseTreeListener):
            if hasattr( listener, "exitExpInstance" ):
                listener.exitExpInstance(self)




    def expInstance(self):

        localctx = CartoSymCSSGrammar.ExpInstanceContext(self, self._ctx, self.state)
        self.enterRule(localctx, 22, self.RULE_expInstance)
        self._la = 0 # Token type
        try:
            self.state = 240
            self._errHandler.sync(self)
            la_ = self._interp.adaptivePredict(self._input,21,self._ctx)
            if la_ == 1:
                self.enterOuterAlt(localctx, 1)
                self.state = 221
                self._errHandler.sync(self)
                _la = self._input.LA(1)
                if _la==39:
                    self.state = 220
                    self.match(CartoSymCSSGrammar.IDENTIFIER)


                self.state = 223
                self.match(CartoSymCSSGrammar.LCBR)
                self.state = 225
                self._errHandler.sync(self)
                _la = self._input.LA(1)
                if (((_la) & ~0x3f) == 0 and ((1 << _la) & 2156088393890) != 0):
                    self.state = 224
                    self.propertyAssignmentInferredList(0)


                self.state = 228
                self._errHandler.sync(self)
                _la = self._input.LA(1)
                if _la==4:
                    self.state = 227
                    self.match(CartoSymCSSGrammar.SEMI)


                self.state = 230
                self.match(CartoSymCSSGrammar.RCBR)
                pass

            elif la_ == 2:
                self.enterOuterAlt(localctx, 2)
                self.state = 231
                self.match(CartoSymCSSGrammar.IDENTIFIER)
                self.state = 232
                self.match(CartoSymCSSGrammar.LPAR)
                self.state = 234
                self._errHandler.sync(self)
                _la = self._input.LA(1)
                if (((_la) & ~0x3f) == 0 and ((1 << _la) & 2156088393890) != 0):
                    self.state = 233
                    self.propertyAssignmentInferredList(0)


                self.state = 237
                self._errHandler.sync(self)
                _la = self._input.LA(1)
                if _la==4:
                    self.state = 236
                    self.match(CartoSymCSSGrammar.SEMI)


                self.state = 239
                self.match(CartoSymCSSGrammar.RPAR)
                pass


        except RecognitionException as re:
            localctx.exception = re
            self._errHandler.reportError(self, re)
            self._errHandler.recover(self, re)
        finally:
            self.exitRule()
        return localctx


    class LhValueContext(ParserRuleContext):
        __slots__ = 'parser'

        def __init__(self, parser, parent:ParserRuleContext=None, invokingState:int=-1):
            super().__init__(parent, invokingState)
            self.parser = parser

        def IDENTIFIER(self):
            return self.getToken(CartoSymCSSGrammar.IDENTIFIER, 0)

        def lhValue(self):
            return self.getTypedRuleContext(CartoSymCSSGrammar.LhValueContext,0)


        def DOT(self):
            return self.getToken(CartoSymCSSGrammar.DOT, 0)

        def LSBR(self):
            return self.getToken(CartoSymCSSGrammar.LSBR, 0)

        def expConstant(self):
            return self.getTypedRuleContext(CartoSymCSSGrammar.ExpConstantContext,0)


        def RSBR(self):
            return self.getToken(CartoSymCSSGrammar.RSBR, 0)

        def getRuleIndex(self):
            return CartoSymCSSGrammar.RULE_lhValue

        def enterRule(self, listener:ParseTreeListener):
            if hasattr( listener, "enterLhValue" ):
                listener.enterLhValue(self)

        def exitRule(self, listener:ParseTreeListener):
            if hasattr( listener, "exitLhValue" ):
                listener.exitLhValue(self)



    def lhValue(self, _p:int=0):
        _parentctx = self._ctx
        _parentState = self.state
        localctx = CartoSymCSSGrammar.LhValueContext(self, self._ctx, _parentState)
        _prevctx = localctx
        _startState = 24
        self.enterRecursionRule(localctx, 24, self.RULE_lhValue, _p)
        try:
            self.enterOuterAlt(localctx, 1)
            self.state = 243
            self.match(CartoSymCSSGrammar.IDENTIFIER)
            self._ctx.stop = self._input.LT(-1)
            self.state = 255
            self._errHandler.sync(self)
            _alt = self._interp.adaptivePredict(self._input,23,self._ctx)
            while _alt!=2 and _alt!=ATN.INVALID_ALT_NUMBER:
                if _alt==1:
                    if self._parseListeners is not None:
                        self.triggerExitRuleEvent()
                    _prevctx = localctx
                    self.state = 253
                    self._errHandler.sync(self)
                    la_ = self._interp.adaptivePredict(self._input,22,self._ctx)
                    if la_ == 1:
                        localctx = CartoSymCSSGrammar.LhValueContext(self, _parentctx, _parentState)
                        self.pushNewRecursionContext(localctx, _startState, self.RULE_lhValue)
                        self.state = 245
                        if not self.precpred(self._ctx, 2):
                            from antlr4.error.Errors import FailedPredicateException
                            raise FailedPredicateException(self, "self.precpred(self._ctx, 2)")
                        self.state = 246
                        self.match(CartoSymCSSGrammar.DOT)
                        self.state = 247
                        self.match(CartoSymCSSGrammar.IDENTIFIER)
                        pass

                    elif la_ == 2:
                        localctx = CartoSymCSSGrammar.LhValueContext(self, _parentctx, _parentState)
                        self.pushNewRecursionContext(localctx, _startState, self.RULE_lhValue)
                        self.state = 248
                        if not self.precpred(self._ctx, 1):
                            from antlr4.error.Errors import FailedPredicateException
                            raise FailedPredicateException(self, "self.precpred(self._ctx, 1)")
                        self.state = 249
                        self.match(CartoSymCSSGrammar.LSBR)
                        self.state = 250
                        self.expConstant()
                        self.state = 251
                        self.match(CartoSymCSSGrammar.RSBR)
                        pass

             
                self.state = 257
                self._errHandler.sync(self)
                _alt = self._interp.adaptivePredict(self._input,23,self._ctx)

        except RecognitionException as re:
            localctx.exception = re
            self._errHandler.reportError(self, re)
            self._errHandler.recover(self, re)
        finally:
            self.unrollRecursionContexts(_parentctx)
        return localctx


    class PropertyAssignmentContext(ParserRuleContext):
        __slots__ = 'parser'

        def __init__(self, parser, parent:ParserRuleContext=None, invokingState:int=-1):
            super().__init__(parent, invokingState)
            self.parser = parser

        def lhValue(self):
            return self.getTypedRuleContext(CartoSymCSSGrammar.LhValueContext,0)


        def COLON(self):
            return self.getToken(CartoSymCSSGrammar.COLON, 0)

        def expression(self):
            return self.getTypedRuleContext(CartoSymCSSGrammar.ExpressionContext,0)


        def getRuleIndex(self):
            return CartoSymCSSGrammar.RULE_propertyAssignment

        def enterRule(self, listener:ParseTreeListener):
            if hasattr( listener, "enterPropertyAssignment" ):
                listener.enterPropertyAssignment(self)

        def exitRule(self, listener:ParseTreeListener):
            if hasattr( listener, "exitPropertyAssignment" ):
                listener.exitPropertyAssignment(self)




    def propertyAssignment(self):

        localctx = CartoSymCSSGrammar.PropertyAssignmentContext(self, self._ctx, self.state)
        self.enterRule(localctx, 26, self.RULE_propertyAssignment)
        try:
            self.enterOuterAlt(localctx, 1)
            self.state = 258
            self.lhValue(0)
            self.state = 259
            self.match(CartoSymCSSGrammar.COLON)
            self.state = 260
            self.expression(0)
        except RecognitionException as re:
            localctx.exception = re
            self._errHandler.reportError(self, re)
            self._errHandler.recover(self, re)
        finally:
            self.exitRule()
        return localctx


    class PropertyAssignmentListContext(ParserRuleContext):
        __slots__ = 'parser'

        def __init__(self, parser, parent:ParserRuleContext=None, invokingState:int=-1):
            super().__init__(parent, invokingState)
            self.parser = parser

        def propertyAssignment(self):
            return self.getTypedRuleContext(CartoSymCSSGrammar.PropertyAssignmentContext,0)


        def propertyAssignmentList(self):
            return self.getTypedRuleContext(CartoSymCSSGrammar.PropertyAssignmentListContext,0)


        def SEMI(self):
            return self.getToken(CartoSymCSSGrammar.SEMI, 0)

        def getRuleIndex(self):
            return CartoSymCSSGrammar.RULE_propertyAssignmentList

        def enterRule(self, listener:ParseTreeListener):
            if hasattr( listener, "enterPropertyAssignmentList" ):
                listener.enterPropertyAssignmentList(self)

        def exitRule(self, listener:ParseTreeListener):
            if hasattr( listener, "exitPropertyAssignmentList" ):
                listener.exitPropertyAssignmentList(self)



    def propertyAssignmentList(self, _p:int=0):
        _parentctx = self._ctx
        _parentState = self.state
        localctx = CartoSymCSSGrammar.PropertyAssignmentListContext(self, self._ctx, _parentState)
        _prevctx = localctx
        _startState = 28
        self.enterRecursionRule(localctx, 28, self.RULE_propertyAssignmentList, _p)
        try:
            self.enterOuterAlt(localctx, 1)
            self.state = 263
            self.propertyAssignment()
            self._ctx.stop = self._input.LT(-1)
            self.state = 270
            self._errHandler.sync(self)
            _alt = self._interp.adaptivePredict(self._input,24,self._ctx)
            while _alt!=2 and _alt!=ATN.INVALID_ALT_NUMBER:
                if _alt==1:
                    if self._parseListeners is not None:
                        self.triggerExitRuleEvent()
                    _prevctx = localctx
                    localctx = CartoSymCSSGrammar.PropertyAssignmentListContext(self, _parentctx, _parentState)
                    self.pushNewRecursionContext(localctx, _startState, self.RULE_propertyAssignmentList)
                    self.state = 265
                    if not self.precpred(self._ctx, 1):
                        from antlr4.error.Errors import FailedPredicateException
                        raise FailedPredicateException(self, "self.precpred(self._ctx, 1)")
                    self.state = 266
                    self.match(CartoSymCSSGrammar.SEMI)
                    self.state = 267
                    self.propertyAssignment() 
                self.state = 272
                self._errHandler.sync(self)
                _alt = self._interp.adaptivePredict(self._input,24,self._ctx)

        except RecognitionException as re:
            localctx.exception = re
            self._errHandler.reportError(self, re)
            self._errHandler.recover(self, re)
        finally:
            self.unrollRecursionContexts(_parentctx)
        return localctx


    class PropertyAssignmentInferredContext(ParserRuleContext):
        __slots__ = 'parser'

        def __init__(self, parser, parent:ParserRuleContext=None, invokingState:int=-1):
            super().__init__(parent, invokingState)
            self.parser = parser

        def propertyAssignment(self):
            return self.getTypedRuleContext(CartoSymCSSGrammar.PropertyAssignmentContext,0)


        def expression(self):
            return self.getTypedRuleContext(CartoSymCSSGrammar.ExpressionContext,0)


        def getRuleIndex(self):
            return CartoSymCSSGrammar.RULE_propertyAssignmentInferred

        def enterRule(self, listener:ParseTreeListener):
            if hasattr( listener, "enterPropertyAssignmentInferred" ):
                listener.enterPropertyAssignmentInferred(self)

        def exitRule(self, listener:ParseTreeListener):
            if hasattr( listener, "exitPropertyAssignmentInferred" ):
                listener.exitPropertyAssignmentInferred(self)




    def propertyAssignmentInferred(self):

        localctx = CartoSymCSSGrammar.PropertyAssignmentInferredContext(self, self._ctx, self.state)
        self.enterRule(localctx, 30, self.RULE_propertyAssignmentInferred)
        try:
            self.state = 275
            self._errHandler.sync(self)
            la_ = self._interp.adaptivePredict(self._input,25,self._ctx)
            if la_ == 1:
                self.enterOuterAlt(localctx, 1)
                self.state = 273
                self.propertyAssignment()
                pass

            elif la_ == 2:
                self.enterOuterAlt(localctx, 2)
                self.state = 274
                self.expression(0)
                pass


        except RecognitionException as re:
            localctx.exception = re
            self._errHandler.reportError(self, re)
            self._errHandler.recover(self, re)
        finally:
            self.exitRule()
        return localctx


    class PropertyAssignmentInferredListContext(ParserRuleContext):
        __slots__ = 'parser'

        def __init__(self, parser, parent:ParserRuleContext=None, invokingState:int=-1):
            super().__init__(parent, invokingState)
            self.parser = parser

        def propertyAssignmentInferred(self):
            return self.getTypedRuleContext(CartoSymCSSGrammar.PropertyAssignmentInferredContext,0)


        def propertyAssignmentInferredList(self):
            return self.getTypedRuleContext(CartoSymCSSGrammar.PropertyAssignmentInferredListContext,0)


        def SEMI(self):
            return self.getToken(CartoSymCSSGrammar.SEMI, 0)

        def COMMA(self):
            return self.getToken(CartoSymCSSGrammar.COMMA, 0)

        def getRuleIndex(self):
            return CartoSymCSSGrammar.RULE_propertyAssignmentInferredList

        def enterRule(self, listener:ParseTreeListener):
            if hasattr( listener, "enterPropertyAssignmentInferredList" ):
                listener.enterPropertyAssignmentInferredList(self)

        def exitRule(self, listener:ParseTreeListener):
            if hasattr( listener, "exitPropertyAssignmentInferredList" ):
                listener.exitPropertyAssignmentInferredList(self)



    def propertyAssignmentInferredList(self, _p:int=0):
        _parentctx = self._ctx
        _parentState = self.state
        localctx = CartoSymCSSGrammar.PropertyAssignmentInferredListContext(self, self._ctx, _parentState)
        _prevctx = localctx
        _startState = 32
        self.enterRecursionRule(localctx, 32, self.RULE_propertyAssignmentInferredList, _p)
        try:
            self.enterOuterAlt(localctx, 1)
            self.state = 278
            self.propertyAssignmentInferred()
            self._ctx.stop = self._input.LT(-1)
            self.state = 288
            self._errHandler.sync(self)
            _alt = self._interp.adaptivePredict(self._input,27,self._ctx)
            while _alt!=2 and _alt!=ATN.INVALID_ALT_NUMBER:
                if _alt==1:
                    if self._parseListeners is not None:
                        self.triggerExitRuleEvent()
                    _prevctx = localctx
                    self.state = 286
                    self._errHandler.sync(self)
                    la_ = self._interp.adaptivePredict(self._input,26,self._ctx)
                    if la_ == 1:
                        localctx = CartoSymCSSGrammar.PropertyAssignmentInferredListContext(self, _parentctx, _parentState)
                        self.pushNewRecursionContext(localctx, _startState, self.RULE_propertyAssignmentInferredList)
                        self.state = 280
                        if not self.precpred(self._ctx, 2):
                            from antlr4.error.Errors import FailedPredicateException
                            raise FailedPredicateException(self, "self.precpred(self._ctx, 2)")
                        self.state = 281
                        self.match(CartoSymCSSGrammar.SEMI)
                        self.state = 282
                        self.propertyAssignmentInferred()
                        pass

                    elif la_ == 2:
                        localctx = CartoSymCSSGrammar.PropertyAssignmentInferredListContext(self, _parentctx, _parentState)
                        self.pushNewRecursionContext(localctx, _startState, self.RULE_propertyAssignmentInferredList)
                        self.state = 283
                        if not self.precpred(self._ctx, 1):
                            from antlr4.error.Errors import FailedPredicateException
                            raise FailedPredicateException(self, "self.precpred(self._ctx, 1)")
                        self.state = 284
                        self.match(CartoSymCSSGrammar.COMMA)
                        self.state = 285
                        self.propertyAssignmentInferred()
                        pass

             
                self.state = 290
                self._errHandler.sync(self)
                _alt = self._interp.adaptivePredict(self._input,27,self._ctx)

        except RecognitionException as re:
            localctx.exception = re
            self._errHandler.reportError(self, re)
            self._errHandler.recover(self, re)
        finally:
            self.unrollRecursionContexts(_parentctx)
        return localctx


    class IdOrConstantContext(ParserRuleContext):
        __slots__ = 'parser'

        def __init__(self, parser, parent:ParserRuleContext=None, invokingState:int=-1):
            super().__init__(parent, invokingState)
            self.parser = parser

        def IDENTIFIER(self):
            return self.getToken(CartoSymCSSGrammar.IDENTIFIER, 0)

        def expConstant(self):
            return self.getTypedRuleContext(CartoSymCSSGrammar.ExpConstantContext,0)


        def TRUE(self):
            return self.getToken(CartoSymCSSGrammar.TRUE, 0)

        def FALSE(self):
            return self.getToken(CartoSymCSSGrammar.FALSE, 0)

        def NULL(self):
            return self.getToken(CartoSymCSSGrammar.NULL, 0)

        def getRuleIndex(self):
            return CartoSymCSSGrammar.RULE_idOrConstant

        def enterRule(self, listener:ParseTreeListener):
            if hasattr( listener, "enterIdOrConstant" ):
                listener.enterIdOrConstant(self)

        def exitRule(self, listener:ParseTreeListener):
            if hasattr( listener, "exitIdOrConstant" ):
                listener.exitIdOrConstant(self)




    def idOrConstant(self):

        localctx = CartoSymCSSGrammar.IdOrConstantContext(self, self._ctx, self.state)
        self.enterRule(localctx, 34, self.RULE_idOrConstant)
        try:
            self.state = 296
            self._errHandler.sync(self)
            token = self._input.LA(1)
            if token in [39]:
                self.enterOuterAlt(localctx, 1)
                self.state = 291
                self.match(CartoSymCSSGrammar.IDENTIFIER)
                pass
            elif token in [36, 37]:
                self.enterOuterAlt(localctx, 2)
                self.state = 292
                self.expConstant()
                pass
            elif token in [22]:
                self.enterOuterAlt(localctx, 3)
                self.state = 293
                self.match(CartoSymCSSGrammar.TRUE)
                pass
            elif token in [23]:
                self.enterOuterAlt(localctx, 4)
                self.state = 294
                self.match(CartoSymCSSGrammar.FALSE)
                pass
            elif token in [21]:
                self.enterOuterAlt(localctx, 5)
                self.state = 295
                self.match(CartoSymCSSGrammar.NULL)
                pass
            else:
                raise NoViableAltException(self)

        except RecognitionException as re:
            localctx.exception = re
            self._errHandler.reportError(self, re)
            self._errHandler.recover(self, re)
        finally:
            self.exitRule()
        return localctx


    class ExpConstantContext(ParserRuleContext):
        __slots__ = 'parser'

        def __init__(self, parser, parent:ParserRuleContext=None, invokingState:int=-1):
            super().__init__(parent, invokingState)
            self.parser = parser

        def NUMERIC_LITERAL(self):
            return self.getToken(CartoSymCSSGrammar.NUMERIC_LITERAL, 0)

        def UNIT(self):
            return self.getToken(CartoSymCSSGrammar.UNIT, 0)

        def HEX_LITERAL(self):
            return self.getToken(CartoSymCSSGrammar.HEX_LITERAL, 0)

        def getRuleIndex(self):
            return CartoSymCSSGrammar.RULE_expConstant

        def enterRule(self, listener:ParseTreeListener):
            if hasattr( listener, "enterExpConstant" ):
                listener.enterExpConstant(self)

        def exitRule(self, listener:ParseTreeListener):
            if hasattr( listener, "exitExpConstant" ):
                listener.exitExpConstant(self)




    def expConstant(self):

        localctx = CartoSymCSSGrammar.ExpConstantContext(self, self._ctx, self.state)
        self.enterRule(localctx, 36, self.RULE_expConstant)
        try:
            self.state = 303
            self._errHandler.sync(self)
            token = self._input.LA(1)
            if token in [37]:
                self.enterOuterAlt(localctx, 1)
                self.state = 298
                self.match(CartoSymCSSGrammar.NUMERIC_LITERAL)
                self.state = 300
                self._errHandler.sync(self)
                la_ = self._interp.adaptivePredict(self._input,29,self._ctx)
                if la_ == 1:
                    self.state = 299
                    self.match(CartoSymCSSGrammar.UNIT)


                pass
            elif token in [36]:
                self.enterOuterAlt(localctx, 2)
                self.state = 302
                self.match(CartoSymCSSGrammar.HEX_LITERAL)
                pass
            else:
                raise NoViableAltException(self)

        except RecognitionException as re:
            localctx.exception = re
            self._errHandler.reportError(self, re)
            self._errHandler.recover(self, re)
        finally:
            self.exitRule()
        return localctx


    class ExpStringContext(ParserRuleContext):
        __slots__ = 'parser'

        def __init__(self, parser, parent:ParserRuleContext=None, invokingState:int=-1):
            super().__init__(parent, invokingState)
            self.parser = parser

        def CHARACTER_LITERAL(self):
            return self.getToken(CartoSymCSSGrammar.CHARACTER_LITERAL, 0)

        def getRuleIndex(self):
            return CartoSymCSSGrammar.RULE_expString

        def enterRule(self, listener:ParseTreeListener):
            if hasattr( listener, "enterExpString" ):
                listener.enterExpString(self)

        def exitRule(self, listener:ParseTreeListener):
            if hasattr( listener, "exitExpString" ):
                listener.exitExpString(self)




    def expString(self):

        localctx = CartoSymCSSGrammar.ExpStringContext(self, self._ctx, self.state)
        self.enterRule(localctx, 38, self.RULE_expString)
        try:
            self.enterOuterAlt(localctx, 1)
            self.state = 305
            self.match(CartoSymCSSGrammar.CHARACTER_LITERAL)
        except RecognitionException as re:
            localctx.exception = re
            self._errHandler.reportError(self, re)
            self._errHandler.recover(self, re)
        finally:
            self.exitRule()
        return localctx


    class ExpArrayContext(ParserRuleContext):
        __slots__ = 'parser'

        def __init__(self, parser, parent:ParserRuleContext=None, invokingState:int=-1):
            super().__init__(parent, invokingState)
            self.parser = parser

        def LSBR(self):
            return self.getToken(CartoSymCSSGrammar.LSBR, 0)

        def RSBR(self):
            return self.getToken(CartoSymCSSGrammar.RSBR, 0)

        def arrayElements(self):
            return self.getTypedRuleContext(CartoSymCSSGrammar.ArrayElementsContext,0)


        def LPAR(self):
            return self.getToken(CartoSymCSSGrammar.LPAR, 0)

        def RPAR(self):
            return self.getToken(CartoSymCSSGrammar.RPAR, 0)

        def getRuleIndex(self):
            return CartoSymCSSGrammar.RULE_expArray

        def enterRule(self, listener:ParseTreeListener):
            if hasattr( listener, "enterExpArray" ):
                listener.enterExpArray(self)

        def exitRule(self, listener:ParseTreeListener):
            if hasattr( listener, "exitExpArray" ):
                listener.exitExpArray(self)




    def expArray(self):

        localctx = CartoSymCSSGrammar.ExpArrayContext(self, self._ctx, self.state)
        self.enterRule(localctx, 40, self.RULE_expArray)
        self._la = 0 # Token type
        try:
            self.state = 317
            self._errHandler.sync(self)
            token = self._input.LA(1)
            if token in [5]:
                self.enterOuterAlt(localctx, 1)
                self.state = 307
                self.match(CartoSymCSSGrammar.LSBR)
                self.state = 309
                self._errHandler.sync(self)
                _la = self._input.LA(1)
                if (((_la) & ~0x3f) == 0 and ((1 << _la) & 2156088393890) != 0):
                    self.state = 308
                    self.arrayElements(0)


                self.state = 311
                self.match(CartoSymCSSGrammar.RSBR)
                pass
            elif token in [7]:
                self.enterOuterAlt(localctx, 2)
                self.state = 312
                self.match(CartoSymCSSGrammar.LPAR)
                self.state = 314
                self._errHandler.sync(self)
                _la = self._input.LA(1)
                if (((_la) & ~0x3f) == 0 and ((1 << _la) & 2156088393890) != 0):
                    self.state = 313
                    self.arrayElements(0)


                self.state = 316
                self.match(CartoSymCSSGrammar.RPAR)
                pass
            else:
                raise NoViableAltException(self)

        except RecognitionException as re:
            localctx.exception = re
            self._errHandler.reportError(self, re)
            self._errHandler.recover(self, re)
        finally:
            self.exitRule()
        return localctx


    class ArrayElementsContext(ParserRuleContext):
        __slots__ = 'parser'

        def __init__(self, parser, parent:ParserRuleContext=None, invokingState:int=-1):
            super().__init__(parent, invokingState)
            self.parser = parser

        def expression(self):
            return self.getTypedRuleContext(CartoSymCSSGrammar.ExpressionContext,0)


        def arrayElements(self):
            return self.getTypedRuleContext(CartoSymCSSGrammar.ArrayElementsContext,0)


        def COMMA(self):
            return self.getToken(CartoSymCSSGrammar.COMMA, 0)

        def getRuleIndex(self):
            return CartoSymCSSGrammar.RULE_arrayElements

        def enterRule(self, listener:ParseTreeListener):
            if hasattr( listener, "enterArrayElements" ):
                listener.enterArrayElements(self)

        def exitRule(self, listener:ParseTreeListener):
            if hasattr( listener, "exitArrayElements" ):
                listener.exitArrayElements(self)



    def arrayElements(self, _p:int=0):
        _parentctx = self._ctx
        _parentState = self.state
        localctx = CartoSymCSSGrammar.ArrayElementsContext(self, self._ctx, _parentState)
        _prevctx = localctx
        _startState = 42
        self.enterRecursionRule(localctx, 42, self.RULE_arrayElements, _p)
        try:
            self.enterOuterAlt(localctx, 1)
            self.state = 320
            self.expression(0)
            self._ctx.stop = self._input.LT(-1)
            self.state = 327
            self._errHandler.sync(self)
            _alt = self._interp.adaptivePredict(self._input,34,self._ctx)
            while _alt!=2 and _alt!=ATN.INVALID_ALT_NUMBER:
                if _alt==1:
                    if self._parseListeners is not None:
                        self.triggerExitRuleEvent()
                    _prevctx = localctx
                    localctx = CartoSymCSSGrammar.ArrayElementsContext(self, _parentctx, _parentState)
                    self.pushNewRecursionContext(localctx, _startState, self.RULE_arrayElements)
                    self.state = 322
                    if not self.precpred(self._ctx, 1):
                        from antlr4.error.Errors import FailedPredicateException
                        raise FailedPredicateException(self, "self.precpred(self._ctx, 1)")
                    self.state = 323
                    self.match(CartoSymCSSGrammar.COMMA)
                    self.state = 324
                    self.expression(0) 
                self.state = 329
                self._errHandler.sync(self)
                _alt = self._interp.adaptivePredict(self._input,34,self._ctx)

        except RecognitionException as re:
            localctx.exception = re
            self._errHandler.reportError(self, re)
            self._errHandler.recover(self, re)
        finally:
            self.unrollRecursionContexts(_parentctx)
        return localctx


    class ExpCallContext(ParserRuleContext):
        __slots__ = 'parser'

        def __init__(self, parser, parent:ParserRuleContext=None, invokingState:int=-1):
            super().__init__(parent, invokingState)
            self.parser = parser

        def IDENTIFIER(self):
            return self.getToken(CartoSymCSSGrammar.IDENTIFIER, 0)

        def LPAR(self):
            return self.getToken(CartoSymCSSGrammar.LPAR, 0)

        def arguments(self):
            return self.getTypedRuleContext(CartoSymCSSGrammar.ArgumentsContext,0)


        def RPAR(self):
            return self.getToken(CartoSymCSSGrammar.RPAR, 0)

        def getRuleIndex(self):
            return CartoSymCSSGrammar.RULE_expCall

        def enterRule(self, listener:ParseTreeListener):
            if hasattr( listener, "enterExpCall" ):
                listener.enterExpCall(self)

        def exitRule(self, listener:ParseTreeListener):
            if hasattr( listener, "exitExpCall" ):
                listener.exitExpCall(self)




    def expCall(self):

        localctx = CartoSymCSSGrammar.ExpCallContext(self, self._ctx, self.state)
        self.enterRule(localctx, 44, self.RULE_expCall)
        try:
            self.enterOuterAlt(localctx, 1)
            self.state = 330
            self.match(CartoSymCSSGrammar.IDENTIFIER)
            self.state = 331
            self.match(CartoSymCSSGrammar.LPAR)
            self.state = 332
            self.arguments(0)
            self.state = 333
            self.match(CartoSymCSSGrammar.RPAR)
        except RecognitionException as re:
            localctx.exception = re
            self._errHandler.reportError(self, re)
            self._errHandler.recover(self, re)
        finally:
            self.exitRule()
        return localctx


    class ArgumentsContext(ParserRuleContext):
        __slots__ = 'parser'

        def __init__(self, parser, parent:ParserRuleContext=None, invokingState:int=-1):
            super().__init__(parent, invokingState)
            self.parser = parser

        def expression(self):
            return self.getTypedRuleContext(CartoSymCSSGrammar.ExpressionContext,0)


        def arguments(self):
            return self.getTypedRuleContext(CartoSymCSSGrammar.ArgumentsContext,0)


        def COMMA(self):
            return self.getToken(CartoSymCSSGrammar.COMMA, 0)

        def getRuleIndex(self):
            return CartoSymCSSGrammar.RULE_arguments

        def enterRule(self, listener:ParseTreeListener):
            if hasattr( listener, "enterArguments" ):
                listener.enterArguments(self)

        def exitRule(self, listener:ParseTreeListener):
            if hasattr( listener, "exitArguments" ):
                listener.exitArguments(self)



    def arguments(self, _p:int=0):
        _parentctx = self._ctx
        _parentState = self.state
        localctx = CartoSymCSSGrammar.ArgumentsContext(self, self._ctx, _parentState)
        _prevctx = localctx
        _startState = 46
        self.enterRecursionRule(localctx, 46, self.RULE_arguments, _p)
        try:
            self.enterOuterAlt(localctx, 1)
            self.state = 336
            self.expression(0)
            self._ctx.stop = self._input.LT(-1)
            self.state = 343
            self._errHandler.sync(self)
            _alt = self._interp.adaptivePredict(self._input,35,self._ctx)
            while _alt!=2 and _alt!=ATN.INVALID_ALT_NUMBER:
                if _alt==1:
                    if self._parseListeners is not None:
                        self.triggerExitRuleEvent()
                    _prevctx = localctx
                    localctx = CartoSymCSSGrammar.ArgumentsContext(self, _parentctx, _parentState)
                    self.pushNewRecursionContext(localctx, _startState, self.RULE_arguments)
                    self.state = 338
                    if not self.precpred(self._ctx, 1):
                        from antlr4.error.Errors import FailedPredicateException
                        raise FailedPredicateException(self, "self.precpred(self._ctx, 1)")
                    self.state = 339
                    self.match(CartoSymCSSGrammar.COMMA)
                    self.state = 340
                    self.expression(0) 
                self.state = 345
                self._errHandler.sync(self)
                _alt = self._interp.adaptivePredict(self._input,35,self._ctx)

        except RecognitionException as re:
            localctx.exception = re
            self._errHandler.reportError(self, re)
            self._errHandler.recover(self, re)
        finally:
            self.unrollRecursionContexts(_parentctx)
        return localctx


    class UnaryLogicalOperatorContext(ParserRuleContext):
        __slots__ = 'parser'

        def __init__(self, parser, parent:ParserRuleContext=None, invokingState:int=-1):
            super().__init__(parent, invokingState)
            self.parser = parser

        def NOT(self):
            return self.getToken(CartoSymCSSGrammar.NOT, 0)

        def getRuleIndex(self):
            return CartoSymCSSGrammar.RULE_unaryLogicalOperator

        def enterRule(self, listener:ParseTreeListener):
            if hasattr( listener, "enterUnaryLogicalOperator" ):
                listener.enterUnaryLogicalOperator(self)

        def exitRule(self, listener:ParseTreeListener):
            if hasattr( listener, "exitUnaryLogicalOperator" ):
                listener.exitUnaryLogicalOperator(self)




    def unaryLogicalOperator(self):

        localctx = CartoSymCSSGrammar.UnaryLogicalOperatorContext(self, self._ctx, self.state)
        self.enterRule(localctx, 48, self.RULE_unaryLogicalOperator)
        try:
            self.enterOuterAlt(localctx, 1)
            self.state = 346
            self.match(CartoSymCSSGrammar.NOT)
        except RecognitionException as re:
            localctx.exception = re
            self._errHandler.reportError(self, re)
            self._errHandler.recover(self, re)
        finally:
            self.exitRule()
        return localctx


    class UnaryArithmeticOperatorContext(ParserRuleContext):
        __slots__ = 'parser'

        def __init__(self, parser, parent:ParserRuleContext=None, invokingState:int=-1):
            super().__init__(parent, invokingState)
            self.parser = parser

        def PLUS(self):
            return self.getToken(CartoSymCSSGrammar.PLUS, 0)

        def MINUS(self):
            return self.getToken(CartoSymCSSGrammar.MINUS, 0)

        def getRuleIndex(self):
            return CartoSymCSSGrammar.RULE_unaryArithmeticOperator

        def enterRule(self, listener:ParseTreeListener):
            if hasattr( listener, "enterUnaryArithmeticOperator" ):
                listener.enterUnaryArithmeticOperator(self)

        def exitRule(self, listener:ParseTreeListener):
            if hasattr( listener, "exitUnaryArithmeticOperator" ):
                listener.exitUnaryArithmeticOperator(self)




    def unaryArithmeticOperator(self):

        localctx = CartoSymCSSGrammar.UnaryArithmeticOperatorContext(self, self._ctx, self.state)
        self.enterRule(localctx, 50, self.RULE_unaryArithmeticOperator)
        self._la = 0 # Token type
        try:
            self.enterOuterAlt(localctx, 1)
            self.state = 348
            _la = self._input.LA(1)
            if not(_la==33 or _la==34):
                self._errHandler.recoverInline(self)
            else:
                self._errHandler.reportMatch(self)
                self.consume()
        except RecognitionException as re:
            localctx.exception = re
            self._errHandler.reportError(self, re)
            self._errHandler.recover(self, re)
        finally:
            self.exitRule()
        return localctx


    class ArithmeticOperatorExpContext(ParserRuleContext):
        __slots__ = 'parser'

        def __init__(self, parser, parent:ParserRuleContext=None, invokingState:int=-1):
            super().__init__(parent, invokingState)
            self.parser = parser

        def POW(self):
            return self.getToken(CartoSymCSSGrammar.POW, 0)

        def getRuleIndex(self):
            return CartoSymCSSGrammar.RULE_arithmeticOperatorExp

        def enterRule(self, listener:ParseTreeListener):
            if hasattr( listener, "enterArithmeticOperatorExp" ):
                listener.enterArithmeticOperatorExp(self)

        def exitRule(self, listener:ParseTreeListener):
            if hasattr( listener, "exitArithmeticOperatorExp" ):
                listener.exitArithmeticOperatorExp(self)




    def arithmeticOperatorExp(self):

        localctx = CartoSymCSSGrammar.ArithmeticOperatorExpContext(self, self._ctx, self.state)
        self.enterRule(localctx, 52, self.RULE_arithmeticOperatorExp)
        try:
            self.enterOuterAlt(localctx, 1)
            self.state = 350
            self.match(CartoSymCSSGrammar.POW)
        except RecognitionException as re:
            localctx.exception = re
            self._errHandler.reportError(self, re)
            self._errHandler.recover(self, re)
        finally:
            self.exitRule()
        return localctx


    class ArithmeticOperatorMulContext(ParserRuleContext):
        __slots__ = 'parser'

        def __init__(self, parser, parent:ParserRuleContext=None, invokingState:int=-1):
            super().__init__(parent, invokingState)
            self.parser = parser

        def MUL(self):
            return self.getToken(CartoSymCSSGrammar.MUL, 0)

        def DIV(self):
            return self.getToken(CartoSymCSSGrammar.DIV, 0)

        def IDIV(self):
            return self.getToken(CartoSymCSSGrammar.IDIV, 0)

        def MOD(self):
            return self.getToken(CartoSymCSSGrammar.MOD, 0)

        def getRuleIndex(self):
            return CartoSymCSSGrammar.RULE_arithmeticOperatorMul

        def enterRule(self, listener:ParseTreeListener):
            if hasattr( listener, "enterArithmeticOperatorMul" ):
                listener.enterArithmeticOperatorMul(self)

        def exitRule(self, listener:ParseTreeListener):
            if hasattr( listener, "exitArithmeticOperatorMul" ):
                listener.exitArithmeticOperatorMul(self)




    def arithmeticOperatorMul(self):

        localctx = CartoSymCSSGrammar.ArithmeticOperatorMulContext(self, self._ctx, self.state)
        self.enterRule(localctx, 54, self.RULE_arithmeticOperatorMul)
        self._la = 0 # Token type
        try:
            self.enterOuterAlt(localctx, 1)
            self.state = 352
            _la = self._input.LA(1)
            if not((((_la) & ~0x3f) == 0 and ((1 << _la) & 4026531840) != 0)):
                self._errHandler.recoverInline(self)
            else:
                self._errHandler.reportMatch(self)
                self.consume()
        except RecognitionException as re:
            localctx.exception = re
            self._errHandler.reportError(self, re)
            self._errHandler.recover(self, re)
        finally:
            self.exitRule()
        return localctx


    class ArithmeticOperatorAddContext(ParserRuleContext):
        __slots__ = 'parser'

        def __init__(self, parser, parent:ParserRuleContext=None, invokingState:int=-1):
            super().__init__(parent, invokingState)
            self.parser = parser

        def MINUS(self):
            return self.getToken(CartoSymCSSGrammar.MINUS, 0)

        def PLUS(self):
            return self.getToken(CartoSymCSSGrammar.PLUS, 0)

        def getRuleIndex(self):
            return CartoSymCSSGrammar.RULE_arithmeticOperatorAdd

        def enterRule(self, listener:ParseTreeListener):
            if hasattr( listener, "enterArithmeticOperatorAdd" ):
                listener.enterArithmeticOperatorAdd(self)

        def exitRule(self, listener:ParseTreeListener):
            if hasattr( listener, "exitArithmeticOperatorAdd" ):
                listener.exitArithmeticOperatorAdd(self)




    def arithmeticOperatorAdd(self):

        localctx = CartoSymCSSGrammar.ArithmeticOperatorAddContext(self, self._ctx, self.state)
        self.enterRule(localctx, 56, self.RULE_arithmeticOperatorAdd)
        self._la = 0 # Token type
        try:
            self.enterOuterAlt(localctx, 1)
            self.state = 354
            _la = self._input.LA(1)
            if not(_la==33 or _la==34):
                self._errHandler.recoverInline(self)
            else:
                self._errHandler.reportMatch(self)
                self.consume()
        except RecognitionException as re:
            localctx.exception = re
            self._errHandler.reportError(self, re)
            self._errHandler.recover(self, re)
        finally:
            self.exitRule()
        return localctx


    class RelationalOperatorContext(ParserRuleContext):
        __slots__ = 'parser'

        def __init__(self, parser, parent:ParserRuleContext=None, invokingState:int=-1):
            super().__init__(parent, invokingState)
            self.parser = parser

        def EQ(self):
            return self.getToken(CartoSymCSSGrammar.EQ, 0)

        def NEQ(self):
            return self.getToken(CartoSymCSSGrammar.NEQ, 0)

        def LT(self):
            return self.getToken(CartoSymCSSGrammar.LT, 0)

        def LTEQ(self):
            return self.getToken(CartoSymCSSGrammar.LTEQ, 0)

        def GT(self):
            return self.getToken(CartoSymCSSGrammar.GT, 0)

        def GTEQ(self):
            return self.getToken(CartoSymCSSGrammar.GTEQ, 0)

        def IN(self):
            return self.getToken(CartoSymCSSGrammar.IN, 0)

        def NOT(self):
            return self.getToken(CartoSymCSSGrammar.NOT, 0)

        def IS(self):
            return self.getToken(CartoSymCSSGrammar.IS, 0)

        def LIKE(self):
            return self.getToken(CartoSymCSSGrammar.LIKE, 0)

        def getRuleIndex(self):
            return CartoSymCSSGrammar.RULE_relationalOperator

        def enterRule(self, listener:ParseTreeListener):
            if hasattr( listener, "enterRelationalOperator" ):
                listener.enterRelationalOperator(self)

        def exitRule(self, listener:ParseTreeListener):
            if hasattr( listener, "exitRelationalOperator" ):
                listener.exitRelationalOperator(self)




    def relationalOperator(self):

        localctx = CartoSymCSSGrammar.RelationalOperatorContext(self, self._ctx, self.state)
        self.enterRule(localctx, 58, self.RULE_relationalOperator)
        try:
            self.state = 371
            self._errHandler.sync(self)
            la_ = self._interp.adaptivePredict(self._input,36,self._ctx)
            if la_ == 1:
                self.enterOuterAlt(localctx, 1)
                self.state = 356
                self.match(CartoSymCSSGrammar.EQ)
                pass

            elif la_ == 2:
                self.enterOuterAlt(localctx, 2)
                self.state = 357
                self.match(CartoSymCSSGrammar.NEQ)
                pass

            elif la_ == 3:
                self.enterOuterAlt(localctx, 3)
                self.state = 358
                self.match(CartoSymCSSGrammar.LT)
                pass

            elif la_ == 4:
                self.enterOuterAlt(localctx, 4)
                self.state = 359
                self.match(CartoSymCSSGrammar.LTEQ)
                pass

            elif la_ == 5:
                self.enterOuterAlt(localctx, 5)
                self.state = 360
                self.match(CartoSymCSSGrammar.GT)
                pass

            elif la_ == 6:
                self.enterOuterAlt(localctx, 6)
                self.state = 361
                self.match(CartoSymCSSGrammar.GTEQ)
                pass

            elif la_ == 7:
                self.enterOuterAlt(localctx, 7)
                self.state = 362
                self.match(CartoSymCSSGrammar.IN)
                pass

            elif la_ == 8:
                self.enterOuterAlt(localctx, 8)
                self.state = 363
                self.match(CartoSymCSSGrammar.NOT)
                self.state = 364
                self.match(CartoSymCSSGrammar.IN)
                pass

            elif la_ == 9:
                self.enterOuterAlt(localctx, 9)
                self.state = 365
                self.match(CartoSymCSSGrammar.IS)
                pass

            elif la_ == 10:
                self.enterOuterAlt(localctx, 10)
                self.state = 366
                self.match(CartoSymCSSGrammar.IS)
                self.state = 367
                self.match(CartoSymCSSGrammar.NOT)
                pass

            elif la_ == 11:
                self.enterOuterAlt(localctx, 11)
                self.state = 368
                self.match(CartoSymCSSGrammar.LIKE)
                pass

            elif la_ == 12:
                self.enterOuterAlt(localctx, 12)
                self.state = 369
                self.match(CartoSymCSSGrammar.NOT)
                self.state = 370
                self.match(CartoSymCSSGrammar.LIKE)
                pass


        except RecognitionException as re:
            localctx.exception = re
            self._errHandler.reportError(self, re)
            self._errHandler.recover(self, re)
        finally:
            self.exitRule()
        return localctx


    class BetweenOperatorContext(ParserRuleContext):
        __slots__ = 'parser'

        def __init__(self, parser, parent:ParserRuleContext=None, invokingState:int=-1):
            super().__init__(parent, invokingState)
            self.parser = parser

        def BETWEEN(self):
            return self.getToken(CartoSymCSSGrammar.BETWEEN, 0)

        def NOT(self):
            return self.getToken(CartoSymCSSGrammar.NOT, 0)

        def getRuleIndex(self):
            return CartoSymCSSGrammar.RULE_betweenOperator

        def enterRule(self, listener:ParseTreeListener):
            if hasattr( listener, "enterBetweenOperator" ):
                listener.enterBetweenOperator(self)

        def exitRule(self, listener:ParseTreeListener):
            if hasattr( listener, "exitBetweenOperator" ):
                listener.exitBetweenOperator(self)




    def betweenOperator(self):

        localctx = CartoSymCSSGrammar.BetweenOperatorContext(self, self._ctx, self.state)
        self.enterRule(localctx, 60, self.RULE_betweenOperator)
        try:
            self.state = 376
            self._errHandler.sync(self)
            token = self._input.LA(1)
            if token in [20]:
                self.enterOuterAlt(localctx, 1)
                self.state = 373
                self.match(CartoSymCSSGrammar.BETWEEN)
                pass
            elif token in [17]:
                self.enterOuterAlt(localctx, 2)
                self.state = 374
                self.match(CartoSymCSSGrammar.NOT)
                self.state = 375
                self.match(CartoSymCSSGrammar.BETWEEN)
                pass
            else:
                raise NoViableAltException(self)

        except RecognitionException as re:
            localctx.exception = re
            self._errHandler.reportError(self, re)
            self._errHandler.recover(self, re)
        finally:
            self.exitRule()
        return localctx



    def sempred(self, localctx:RuleContext, ruleIndex:int, predIndex:int):
        if self._predicates == None:
            self._predicates = dict()
        self._predicates[6] = self.stylingRuleList_sempred
        self._predicates[9] = self.tuple_sempred
        self._predicates[10] = self.expression_sempred
        self._predicates[12] = self.lhValue_sempred
        self._predicates[14] = self.propertyAssignmentList_sempred
        self._predicates[16] = self.propertyAssignmentInferredList_sempred
        self._predicates[21] = self.arrayElements_sempred
        self._predicates[23] = self.arguments_sempred
        pred = self._predicates.get(ruleIndex, None)
        if pred is None:
            raise Exception("No predicate with index:" + str(ruleIndex))
        else:
            return pred(localctx, predIndex)

    def stylingRuleList_sempred(self, localctx:StylingRuleListContext, predIndex:int):
            if predIndex == 0:
                return self.precpred(self._ctx, 1)
         

    def tuple_sempred(self, localctx:TupleContext, predIndex:int):
            if predIndex == 1:
                return self.precpred(self._ctx, 1)
         

    def expression_sempred(self, localctx:ExpressionContext, predIndex:int):
            if predIndex == 2:
                return self.precpred(self._ctx, 12)
         

            if predIndex == 3:
                return self.precpred(self._ctx, 10)
         

            if predIndex == 4:
                return self.precpred(self._ctx, 9)
         

            if predIndex == 5:
                return self.precpred(self._ctx, 8)
         

            if predIndex == 6:
                return self.precpred(self._ctx, 7)
         

            if predIndex == 7:
                return self.precpred(self._ctx, 5)
         

            if predIndex == 8:
                return self.precpred(self._ctx, 4)
         

            if predIndex == 9:
                return self.precpred(self._ctx, 3)
         

            if predIndex == 10:
                return self.precpred(self._ctx, 19)
         

            if predIndex == 11:
                return self.precpred(self._ctx, 13)
         

    def lhValue_sempred(self, localctx:LhValueContext, predIndex:int):
            if predIndex == 12:
                return self.precpred(self._ctx, 2)
         

            if predIndex == 13:
                return self.precpred(self._ctx, 1)
         

    def propertyAssignmentList_sempred(self, localctx:PropertyAssignmentListContext, predIndex:int):
            if predIndex == 14:
                return self.precpred(self._ctx, 1)
         

    def propertyAssignmentInferredList_sempred(self, localctx:PropertyAssignmentInferredListContext, predIndex:int):
            if predIndex == 15:
                return self.precpred(self._ctx, 2)
         

            if predIndex == 16:
                return self.precpred(self._ctx, 1)
         

    def arrayElements_sempred(self, localctx:ArrayElementsContext, predIndex:int):
            if predIndex == 17:
                return self.precpred(self._ctx, 1)
         

    def arguments_sempred(self, localctx:ArgumentsContext, predIndex:int):
            if predIndex == 18:
                return self.precpred(self._ctx, 1)
         




