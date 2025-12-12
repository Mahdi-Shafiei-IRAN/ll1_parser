
# ll1_app/parser_logic.py

import collections
import re

class LL1Parser:
    def __init__(self, grammar):
        self.grammar = grammar
        self.non_terminals = set(grammar.keys())
        self.terminals = self._find_terminals()
        self.start_symbol = list(grammar.keys())[0] 
        self.first_sets = {}
        self.follow_sets = {}
        self.parse_table = {}
        self.results = {} 

    def _find_terminals(self):
        terminals = set()
        for prods in self.grammar.values():
            for prod_list in prods:
                for symbol in prod_list.split():
                    if symbol not in self.non_terminals and symbol != 'epsilon':
                        terminals.add(symbol)
        terminals.add('$')
        return terminals

    def calculate_first_of_string(self, production):
        symbols = production.split()
        first_set = set()
        if not symbols or symbols == ['epsilon']: return {'epsilon'}
        i = 0
        while i < len(symbols):
            symbol = symbols[i]
            if symbol in self.terminals:
                first_set.add(symbol); break
            if symbol in self.non_terminals:
                current_first = self.first_sets[symbol]
                first_set.update(current_first - {'epsilon'})
                if 'epsilon' not in current_first: break
            i += 1
        if i == len(symbols): first_set.add('epsilon')
        return first_set

    def calculate_first(self):
        changed = True
        for non_terminal in self.non_terminals: self.first_sets[non_terminal] = set()
        while changed:
            changed = False
            for non_terminal, productions in self.grammar.items():
                for production in productions:
                    old_size = len(self.first_sets[non_terminal])
                    symbols = production.split()
                    if not symbols or symbols == ['epsilon']:
                        if 'epsilon' not in self.first_sets[non_terminal]:
                            self.first_sets[non_terminal].add('epsilon'); changed = True
                        continue
                    i = 0
                    while i < len(symbols):
                        symbol = symbols[i]
                        if symbol in self.terminals:
                            if symbol not in self.first_sets[non_terminal]: self.first_sets[non_terminal].add(symbol); changed = True
                            break 
                        elif symbol in self.non_terminals:
                            new_first = self.first_sets[symbol] - {'epsilon'}
                            if not new_first.issubset(self.first_sets[non_terminal]): self.first_sets[non_terminal].update(new_first); changed = True
                            if 'epsilon' not in self.first_sets[symbol]: break 
                            i += 1
                        else: break
                    if i == len(symbols) and 'epsilon' not in self.first_sets[non_terminal]:
                         self.first_sets[non_terminal].add('epsilon'); changed = True
                    if len(self.first_sets[non_terminal]) > old_size: changed = True
        
        formatted_first = {}
        for k, v in self.first_sets.items():
            display_set = {x if x != 'epsilon' else 'ε' for x in v}
            formatted_first[k] = ', '.join(sorted(display_set))
        self.results['first'] = formatted_first

    def calculate_follow(self):
        changed = True
        for non_terminal in self.non_terminals: self.follow_sets[non_terminal] = set()
        self.follow_sets[self.start_symbol].add('$')
        while changed:
            changed = False
            for non_terminal, productions in self.grammar.items():
                for production in productions:
                    symbols = production.split()
                    for i, symbol_B in enumerate(symbols):
                        if symbol_B in self.non_terminals:
                            old_size = len(self.follow_sets[symbol_B])
                            j = i + 1
                            while j < len(symbols):
                                symbol_C = symbols[j]
                                current_first = {symbol_C} if symbol_C in self.terminals else self.first_sets[symbol_C]
                                new_follow = current_first - {'epsilon'}
                                if not new_follow.issubset(self.follow_sets[symbol_B]): self.follow_sets[symbol_B].update(new_follow); changed = True
                                if 'epsilon' not in current_first: break
                                j += 1
                            if j == len(symbols):
                                new_follow = self.follow_sets[non_terminal]
                                if not new_follow.issubset(self.follow_sets[symbol_B]): self.follow_sets[symbol_B].update(new_follow); changed = True
                            if len(self.follow_sets[symbol_B]) > old_size: changed = True
        
        formatted_follow = {}
        for k, v in self.follow_sets.items(): formatted_follow[k] = ', '.join(sorted(v))
        self.results['follow'] = formatted_follow

    def build_parse_table_and_check_ll1(self):
        is_ll1 = True
        self.results['collisions'] = []
        for nt in self.non_terminals: self.parse_table[nt] = {t: None for t in self.terminals}
        
        for non_terminal, productions in self.grammar.items():
            for production in productions:
                first_of_prod = self.calculate_first_of_string(production)
                target_terminals = set()
                if 'epsilon' in first_of_prod:
                    target_terminals.update(self.follow_sets[non_terminal])
                    target_terminals.update(first_of_prod - {'epsilon'})
                else: target_terminals.update(first_of_prod)
                
                prod_display = production if production != 'epsilon' else 'ε'
                for t in target_terminals:
                    if t == 'epsilon': continue
                    if self.parse_table[non_terminal][t] is not None:
                        prev_prod = self.parse_table[non_terminal][t].split('->')[1].strip()
                        self.results['collisions'].append({'nt': non_terminal, 't': t, 'previous': f"{non_terminal} -> {prev_prod}", 'new': f"{non_terminal} -> {prod_display}"})
                        is_ll1 = False
                    else: self.parse_table[non_terminal][t] = f"{non_terminal} -> {prod_display}"

        self.results['is_ll1'] = is_ll1
        header = sorted([t for t in self.terminals if t != 'epsilon'])
        table_data = {'header': ['NT'] + header, 'rows': []}
        for nt in sorted(self.non_terminals):
            row = [nt]
            for t in header:
                cell = self.parse_table[nt][t]
                row.append(cell.split('->')[1].strip() if cell else '')
            table_data['rows'].append(row)
        self.results['parse_table'] = table_data
        return self.results

    # --- متد جدید برای بررسی رشته ورودی ---
    def parse_input_string(self, input_string):
        """
        رشته ورودی را می‌گیرد و مراحل تجزیه پشته‌ای را برمی‌گرداند.
        """
        if not self.results.get('is_ll1', False):
            return {'accepted': False, 'error': 'برای تجزیه رشته، گرامر باید LL(1) باشد.'}

        # آماده‌سازی توکن‌ها (جدا کردن با فاصله و افزودن $)
        tokens = input_string.strip().split() + ['$']
        stack = ['$', self.start_symbol]
        
        parse_steps = [] # ذخیره مراحل برای نمایش در جدول
        cursor = 0
        accepted = False
        error_msg = None

        while len(stack) > 0:
            top = stack[-1]
            current_token = tokens[cursor]
            
            # ثبت وضعیت فعلی
            step_record = {
                'stack': ' '.join(stack),
                'input': ' '.join(tokens[cursor:]),
                'action': ''
            }

            if top == current_token:
                if top == '$':
                    step_record['action'] = 'Accepted ✅'
                    accepted = True
                    parse_steps.append(step_record)
                    break
                else:
                    step_record['action'] = f'Match {top}'
                    stack.pop()
                    cursor += 1
            
            elif top in self.terminals:
                step_record['action'] = 'Error: Terminal Mismatch ❌'
                error_msg = f"خطا: انتظار '{top}' را داشتیم اما '{current_token}' یافت شد."
                parse_steps.append(step_record)
                break
            
            elif top in self.non_terminals:
                if current_token not in self.parse_table[top] or self.parse_table[top][current_token] is None:
                     step_record['action'] = 'Error: No Rule in Table ❌'
                     error_msg = f"خطا: هیچ قانونی در جدول برای M[{top}, {current_token}] یافت نشد."
                     parse_steps.append(step_record)
                     break
                
                production_rule = self.parse_table[top][current_token] # فرمت: NT -> X Y Z
                rhs = production_rule.split('->')[1].strip()
                
                step_record['action'] = f'Output: {production_rule}'
                stack.pop()
                
                # اگر تولید epsilon (یا ε) نباشد، سمت راست را معکوس کرده و به پشته اضافه می‌کنیم
                if rhs != 'epsilon' and rhs != 'ε':
                    symbols = rhs.split()
                    for sym in reversed(symbols):
                        stack.append(sym)
            
            else:
                 step_record['action'] = 'Error: Unknown Symbol ❌'
                 error_msg = "خطای ناشناخته."
                 parse_steps.append(step_record)
                 break
            
            parse_steps.append(step_record)

        return {
            'accepted': accepted,
            'steps': parse_steps,
            'error': error_msg
        }

def parse_grammar_input(text):
    parsed_grammar = {}
    lines = [line.strip() for line in text.split('\n') if line.strip()]
    if not lines: return None, "خطا: گرامری وارد نشده است."
    for line in lines:
        if '->' not in line: return None, f"خطا در خط '{line}': علامت '->' یافت نشد."
        try:
            lhs, rhs_str = line.split('->', 1)
            lhs = lhs.strip()
            rhs_str = rhs_str.strip()
            if not lhs or not rhs_str: return None, f"خطا در خط '{line}': سمت چپ یا راست خالی است."
            productions = []
            for prod in rhs_str.split('|'):
                cleaned = re.sub(r'\s+', ' ', prod.strip()).strip()
                if cleaned: productions.append(cleaned)
            if productions:
                if lhs in parsed_grammar: parsed_grammar[lhs].extend(productions)
                else: parsed_grammar[lhs] = productions
        except Exception as e: return None, f"خطا در تجزیه خط '{line}': {e}"
    if not parsed_grammar: return None, "خطا: هیچ قانون تولید معتبری یافت نشد."
    return parsed_grammar, None