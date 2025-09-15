from ptree import PTree, Node

tree = PTree(Node("H0",("B","C")),0.5)
#node, children = tree.root

#print("node:",node,"children",children)

t = (1,2,4,5)
print(t)
lst = list(t)
lst.insert(2,3)
t = tuple(lst)
print(t)


print("H" + str(5))
for j in range(1,5): 
    for i in reversed(range(j)):
        print("[",i,",",j,"]")

""" if rule.derivation_length() == 2 and evar == rule.derivation[0]:
                        new_rule = PRule(rule.variable,(rule.derivation[1],),rule.probability*epsilon_rules[var[0]]*(1-epsilon_rules[var[0]]))
                        new_rules.append(new_rule)
                        new_rule = PRule(rule.variable, rule.derivation,rule.probability*(1-epsilon_rules[var[0]]))
                        new_rules.append(new_rule)
                        old_rules.append(rule)
                    elif rule.derivation_length() == 2 and evar == rule.derivation[1]:
                        new_rule = PRule(rule.variable,(rule.derivation[0],),rule.probability*epsilon_rules[var[0]]*(1-epsilon_rules[var[0]]))
                        new_rules.append(new_rule)
                        new_rule = PRule(rule.variable, rule.derivation,rule.probability*(1-epsilon_rules[var[0]]))
                        new_rules.append(new_rule)
                        old_rules.append(rule)
                    elif rule.derivation_length() == 1 and evar == rule.derivation[0]:
        #-------going over all the epislon rules and recalculating their probabilities
        for var in near_cnf.rules.items():   
            for rule in var[1]:
                old_prob = rule.probability
                #----if the variable allows epsilon, update the probabilities of the other rules and if one of the rules includs the variable in the derivation, update it as well
                if var[0] in epsilon_rules.keys():
                    rule.probability = float(old_prob/(1-epsilon_rules[var[0]]))
                    if rule.derivation_length() == 2 and var[0] == rule.derivation[0]:
                        new_rule = PRule(rule.variable,(rule.derivation[1],),rule.probability*epsilon_rules[var[0]]*(1-epsilon_rules[var[0]]))
                        new_rules.append(new_rule)
                        new_rule = PRule(rule.variable, rule.derivation,rule.probability*(1-epsilon_rules[var[0]]))
                        new_rules.append(new_rule)
                        old_rules.append(rule)
                    elif rule.derivation_length() == 2 and var[0] == rule.derivation[1]:
                        new_rule = PRule(rule.variable,(rule.derivation[0],),rule.probability*epsilon_rules[var[0]]*(1-epsilon_rules[var[0]]))
                        new_rules.append(new_rule)
                        new_rule = PRule(rule.variable, rule.derivation,rule.probability*(1-epsilon_rules[var[0]]))
                        new_rules.append(new_rule)
                        old_rules.append(rule)
                #----if there is a variable in the derivation that allows epislon, add new rules without the variable and update the probabilities
                else:
                    for erule in epsilon_rules.keys():
                        if rule.derivation_length() == 2 and erule == rule.derivation[0]:
                            previous_rule = near_cnf.is_similar_to_rule(rule.variable,(rule.derivation[1],))
                            new_rule = PRule(rule.variable,(rule.derivation[1],),previous_rule+old_prob*epsilon_rules[erule])
                            new_rules.append(new_rule)
                            new_rule = PRule(rule.variable, rule.derivation,old_prob*(1-epsilon_rules[erule]))
                            new_rules.append(new_rule)
                            old_rules.append(rule)
                        elif rule.derivation_length() == 2 and erule == rule.derivation[1]:
                            previous_rule = near_cnf.is_similar_to_rule(rule.variable,(rule.derivation[0],))
                            new_rule = PRule(rule.variable,(rule.derivation[0],),previous_rule+old_prob*epsilon_rules[erule])
                            new_rules.append(new_rule)
                            new_rule = PRule(rule.variable, rule.derivation,old_prob*(1-epsilon_rules[erule]))
                            new_rules.append(new_rule)
                            old_rules.append(rule)
        for i in new_rules:
            near_cnf.add_rule(i)
        for i in old_rules:
            near_cnf.remove_rule(i)"""