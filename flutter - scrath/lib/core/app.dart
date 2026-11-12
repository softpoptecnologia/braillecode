import 'package:flutter/material.dart';
import 'package:brillecode/features/scanner/presentation/pages/home_page.dart';

class BrilleCodeApp extends StatelessWidget {
  const BrilleCodeApp({super.key});

  @override
  Widget build(BuildContext context) {
    return MaterialApp(
      title: 'BrailleCode',
      debugShowCheckedModeBanner: false,
      theme: ThemeData(
        colorScheme: ColorScheme.fromSeed(
          seedColor: Colors.blue,
          brightness: Brightness.light,
        ),
        useMaterial3: true,
      ),
      home: const HomePage(),
    );
  }
}



