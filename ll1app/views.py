

# ll1_app/views.py

from django.shortcuts import render
from .parser_logic import LL1Parser, parse_grammar_input

def ll1_checker_view(request):
    
    default_grammar = "E -> T E'\nE' -> + T E' | epsilon\nT -> F T'\nT' -> * F T' | epsilon\nF -> ( E ) | id"
    default_string = "id + id * id" # رشته پیش‌فرض برای تست
    
    context = {
        'default_grammar': default_grammar,
        'default_string': default_string
    }
    
    if request.method == 'POST':
        grammar_text = request.POST.get('grammar_input', '')
        test_string = request.POST.get('test_string', '') # دریافت رشته تست
        
        context['last_input'] = grammar_text
        context['last_string'] = test_string
        
        parsed_grammar, error_message = parse_grammar_input(grammar_text)
        
        if error_message:
            context['error'] = error_message
        else:
            try:
                parser = LL1Parser(parsed_grammar)
                parser.calculate_first()
                parser.calculate_follow()
                results = parser.build_parse_table_and_check_ll1()
                
                # اگر رشته ورودی وجود داشت و گرامر LL(1) بود، آن را پارس کن
                if test_string and results['is_ll1']:
                    parse_result = parser.parse_input_string(test_string)
                    context['parse_result'] = parse_result
                
                context['results'] = results
                context['parsed_grammar'] = parsed_grammar
                
            except Exception as e:
                context['error'] = f"خطای پردازش داخلی: {e}"

    return render(request, 'index.html', context)