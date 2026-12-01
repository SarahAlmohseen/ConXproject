//
//  ContentView.swift
//  ConXapp
//
//  Created by Sara on 16/06/1448 AH.
//

import SwiftUI

struct ContentView: View {
    var body: some View {
        VStack(spacing: 16) {
            Image(systemName: "network")
                .font(.system(size: 64))

            Text("ConX")
                .font(.largeTitle)
                .fontWeight(.bold)

            Text("Your Community, Connected.")
                .foregroundStyle(.secondary)
        }
        .padding()
    }
}

#Preview {
    ContentView()
}