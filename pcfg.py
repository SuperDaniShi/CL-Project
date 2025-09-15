import copy
from ptree import PTree, Node


class PRule(object):
    def __init__(self, variable, derivation, probability):
        self.variable = str(variable)
        self.derivation = tuple(derivation)
        self.probability = float(probability)

    def derivation_length(self):
        return len(self.derivation)

    def __repr__(self):
        compact_derivation = " ".join(self.derivation)
        return (
            self.variable
            + " -> "
            + compact_derivation
            + " ("
            + str(self.probability)
            + ")"
        )

    def __eq__(self, other):
        try:
            return (
                self.variable == other.variable and self.derivation == other.derivation
            )
        except Exception:
            return False


class PCFG(object):
    def __init__(self, start_variable="S", rules=None):
        self.rules = {}
        # A dictionary mapping each variable to a list of rules where it appears on the left-hand side
        if rules is not None:
            for rule in rules:
                self.add_rule(rule)
        self.start = start_variable  # Start symbol of the grammar

    def add_rule(self, rule):
        """
        Adds a rule to dictionary of rules in grammar.
        """
        if rule.variable not in self.rules:
            self.rules[rule.variable] = []
        self.rules[rule.variable].append(rule)

    def remove_rule(self, rule):
        """
        Removes a rule from dictionary of rules in grammar.
        """
        try:
            self.rules[rule.variable].remove(rule)
        except KeyError:
            pass
        except ValueError:
            pass

    def to_near_cnf(self):
        """
        Returns an equivalent near-CNF grammar.
        """
        near_cnf = PCFG(start_variable="S0")
        #------add a new start variable------
        near_cnf.add_rule(PRule("S0",self.start,1))

        #------Convert Long rules------
        i = 0 #help varialbe counter
        for var in self.rules.values():
            for rule in var:
                if rule.derivation_length() > 2:
                    v = rule.variable
                    der = list(rule.derivation)
                    new_rule = PRule(v,(der[0],"H"+str(i)),rule.probability)
                    near_cnf.add_rule(new_rule)
                    der.pop(0)
                    prev_v = new_rule.variable
                    while len(der) > 2:
                        new_rule = PRule("H"+str(i),(der[0],"H"+str(i+1),1))
                        i+=1
                        der.pop(0)
                        near_cnf.add_rule(new_rule)
                    new_rule = PRule("H"+str(i),(der[0],der[1]),1)
                    i+=1
                    near_cnf.add_rule(new_rule)
                else:
                    near_cnf.add_rule(rule)

        #-----Convert mixed rules (terminals and symbols) and long terminal rules
        new_rules = [] #---rules to add to the near-CNF
        old_rules = [] #---rules to delete from the near-CNF
        epsilon_rules = {}
        junctions = near_cnf.rules.keys()
        for var in near_cnf.rules.values():
            for rule in var:
                if rule.derivation_length() == 0:
                    #----this collects all the epsilon rules and saves the variables that allow epsilon and their probabilities----
                    epsilon_rules[rule.variable] = rule.probability
                    old_rules.append(rule)
                if rule.derivation_length() == 2:
                    #----Rule type: A -> cB
                    if (rule.derivation[0] not in junctions) and (rule.derivation[1] in junctions):
                        old_rules.append(rule)
                        new_rule = PRule(rule.variable,("H"+str(i),rule.derivation[1]),rule.probability)
                        new_rules.append(new_rule)
                        new_rule = PRule("H"+str(i),(rule.derivation[0],),1)
                        new_rules.append(new_rule)
                        i+=1
                    #----Rule type: A -> Bc
                    elif (rule.derivation[0] in junctions) and (rule.derivation[1] not in junctions):
                        old_rules.append(rule)
                        new_rule = PRule(rule.variable,(rule.derivation[0],"H"+str(i)),rule.probability)
                        new_rules.append(new_rule)
                        new_rule = PRule("H"+str(i),(rule.derivation[1],),1)
                        new_rules.append(new_rule)
                        i+=1
                    #----Rule type: A -> bc
                    elif (rule.derivation[0] not in junctions) and (rule.derivation[1] not in junctions):
                        old_rules.append(rule)
                        new_rule = PRule(rule.variable,("H"+str(i),"H"+str(i+1)),rule.probability)
                        new_rules.append(new_rule)
                        new_rule = PRule("H"+str(i),(rule.derivation[0],),1)
                        new_rules.append(new_rule)
                        new_rule = PRule("H"+str(i+1),(rule.derivation[1],),1)
                        new_rules.append(new_rule)
                        i+=2
        #---updates the near-CNF item with the new rules to be added and removes the rules to be deleted
        for i in new_rules:
            near_cnf.add_rule(i)
        for i in old_rules:
            near_cnf.remove_rule(i)
        new_rules.clear()
        old_rules.clear()

        #-----Updates the rules according to the appearence of epsilon rules in the grammer. For the notation, "A" is a variable that allows epsilon.
        while len(epsilon_rules) > 0:
            evar = epsilon_rules.popitem()          #----This dictionary has all the variables that had epsilon rules as keys and the probabilities of the epsilon rules as values
            for var, rules in near_cnf.rules.items():
                for rule in rules:
                    if var != near_cnf.start: #--- A != S0
                        if evar[0] == var:
                            #----Rule type: A --> B C
                            rule.probability = float(rule.probability/(1-evar[1]))
                        if evar[0] == rule.derivation[0]:
                            try:
                                if evar[0] == rule.derivation[1]:
                                    #----Rule type: C --> A A
                                    new_rule = PRule(rule.variable, rule.derivation,rule.probability*(1-evar[1]))
                                    new_rules.append(new_rule)
                                    h = near_cnf.is_similar_to_rule(rule.variable,(rule.derivation[1],))    #---check if the new rule exists with a different probability
                                    new_rule = PRule(rule.variable,(rule.derivation[1],),h+rule.probability*evar[1]*(1-evar[1]))
                                    new_rules.append(new_rule)
                                    if h != 0:
                                        old_rules.append(PRule(rule.variable,(rule.derivation[1],),h))
                                    if rule.variable not in epsilon_rules.keys():
                                        epsilon_rules[rule.variable] = rule.probability*evar[1]*evar[1]
                                    old_rules.append(rule)
                                else:
                                    #----Rule type: C --> A B
                                    new_rule = PRule(rule.variable, rule.derivation,rule.probability*(1-evar[1]))
                                    new_rules.append(new_rule)
                                    h = near_cnf.is_similar_to_rule(rule.variable,(rule.derivation[1],))    #---check if the new rule exists with a different probability
                                    new_rule = PRule(rule.variable,(rule.derivation[1],),h+rule.probability*evar[1])
                                    new_rules.append(new_rule)
                                    if h != 0:
                                        old_rules.append(PRule(rule.variable,(rule.derivation[1],),h))
                                    old_rules.append(rule)
                            except(IndexError):
                                    #----Rule type: C --> A
                                new_rule = PRule(rule.variable, rule.derivation,rule.probability*(1-evar[1]))
                                new_rules.append(new_rule)
                                if rule.variable not in epsilon_rules.keys():
                                    epsilon_rules[rule.variable] = rule.probability*evar[1]*evar[1]
                                old_rules.append(rule)
                        else:
                            try:
                                if evar[0] == rule.derivation[1]:
                                    #----Rule type: C --> B A
                                    new_rule = PRule(rule.variable, rule.derivation,rule.probability*(1-evar[1]))
                                    new_rules.append(new_rule)
                                    h = near_cnf.is_similar_to_rule(rule.variable,(rule.derivation[0],))        #---check if the new rule exists with a different probability
                                    new_rule = PRule(rule.variable,(rule.derivation[0],),h+rule.probability*evar[1])
                                    new_rules.append(new_rule)
                                    if h != 0:
                                        old_rules.append(PRule(rule.variable,(rule.derivation[1],),h))
                                    old_rules.append(rule)
                            except(IndexError):
                                continue
            
            #---updates the near-CNF item with the new rules to be added and removes the rules to be deleted
            for i in new_rules:
                near_cnf.add_rule(i)
            new_rules.clear()
            for i in old_rules:
                near_cnf.remove_rule(i)
            old_rules.clear()

        return near_cnf

    def is_similar_to_rule(self,v,der):
        """
        Finds if a rule already exists with the same variable and derivation with another probability.
        If there is such rule, it returns the probability of the similar rule. If not it returns 0
        """
        for var in self.rules.values():
            for r in var:
                if r.variable == v and r.derivation == der:
                    return r.probability
        return 0
    
    def cky_parser(self, string):
        """
        Parses the input string given the grammar, using the probabilistic CKY algorithm.
        If the string has been generated by the grammar - returns a most likely parse tree for the input string.
        Otherwise - returns None.
        The CFG is given in near-CNF.
        """
        strlst = [None] + string.split()
        matrix = [[[] for _ in range(len(strlst))] for _ in range(len(strlst))]
        for j in range(1, len(strlst)):
            for lhs in self.rules:
                for rule in self.rules[lhs]:
                    if strlst[j] in rule.derivation:
                        matrix[j-1][j].append(PTree(Node(lhs,(strlst[j],)),rule.probability))
            for i in reversed(range(j)):
                for k in range(i+1,j):
                    for B in matrix[i][k]:
                        for C in matrix[k][j]:
                            for lhs in self.rules:
                                for rule in self.rules[lhs]:
                                    if B.root and C.root and (B.root.key,C.root.key) == rule.derivation:
                                        update = False
                                        for tree in matrix[i][j]:
                                            if tree.root.key == lhs:
                                                if tree.probability < rule.probability*B.probability*C.probability:
                                                    tree.probability = rule.probability*B.probability*C.probability
                                                    tree.root = Node(lhs,(B.root,C.root))
                                                update = True
                                        if not update:
                                            matrix[i][j].append(PTree(Node(lhs,(B.root,C.root)),rule.probability*B.probability*C.probability))
                while_update = True                    
                while(while_update):
                    while_update=False
                    for lhs in self.rules:
                        for rule in self.rules[lhs]:
                            for tree in matrix[i][j]:
                                if tree.root and rule.derivation_length() == 1 and tree.root.key == rule.derivation[0]:
                                    found = False
                                    for t in matrix[i][j]:
                                        if t.root and t.root.key == lhs:
                                            found = True
                                            if t.probability < rule.probability*tree.probability:
                                                t.probability = rule.probability*tree.probability
                                                while_update = True
                                    if not found:
                                        matrix[i][j].append(PTree(Node(lhs,(tree.root,)),rule.probability*tree.probability))
                                        while_update = True
        max_tree = PTree()
        for tree in matrix[0][len(strlst)-1]:
            if self.start in tree.root.key:
                if tree.probability > max_tree.probability and tree.probability > 2**-50:
                    max_tree = tree
        return max_tree

    def is_valid_grammar(self):
        """
        Validates that the grammar is legal (meaning - the probabilities of the rules for each variable sum to 1).
        """
        sum = 0
        for var in self.rules.values():
            for rule in var:
                sum += rule.probability
            if sum + 0.0001 < 1 or sum + 0.0001 > 1.0001:
                return False
            sum = 0
        return True

    def adjust_near_cnf_ptree(self, ptree, changes:dict):
        """
        THIS METHOD IS RELEVANT ONLY FOR THE BONUS QUSETION.
        Adjusts a PTree derived by a grammar converted to near-CNF, to the equivalent PTree of the original grammar.
        """
        # TODO implement this method (for the bonus question)
        return PTree()


class PCFGChange(object):
    NEW_START = "new_start"
    EPSILON_RULE = "epsilon_rule"
    AUXILIARY = "auxiliary"

    def __init__(self, rule, change_type, info=None):
        """
        THIS CLASS IS RELEVANT ONLY FOR THE BONUS QUSETION.
        Documents the specific change done on a PCFG.
        """
        assert change_type in (
            PCFGChange.NEW_START,
            PCFGChange.EPSILON_RULE,
            PCFGChange.AUXILIARY,
        )
        self.rule = rule
        self.change_type = change_type
        self.info = info
