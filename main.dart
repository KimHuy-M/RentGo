import 'package:flutter/material.dart';
import 'package:webview_flutter/webview_flutter.dart';

void main() => runApp(const MaterialApp(home: Demo()));
class Demo extends StatefulWidget {
  const Demo({super.key});
  @override
  State<Demo> createState() => _DemoState();
}
class _DemoState extends State<Demo> {
  late final WebViewController controller = WebViewController()
    ..setJavaScriptMode(JavaScriptMode.unrestricted)
    ..setNavigationDelegate(NavigationDelegate(onNavigationRequest: (r) =>
      Uri.parse(r.url).origin == 'http://10.0.2.2:8765'
        ? NavigationDecision.navigate : NavigationDecision.prevent))
    ..loadRequest(Uri.parse('http://10.0.2.2:8765'));
  @override
  Widget build(BuildContext context) => Scaffold(
    appBar: AppBar(title: const Text('RentGo â€¢ Demo')),
    body: SafeArea(child: WebViewWidget(controller: controller)));
}
