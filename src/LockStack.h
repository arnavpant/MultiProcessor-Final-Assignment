#ifndef LOCK_STACK_H
#define LOCK_STACK_H

#include <omp.h>
#include <optional>
#include <climits>

class LockStack {
private:
    struct Node {
        int value;
        Node* next;
        Node(int v) : value(v), next(nullptr) {}
    };

    Node* head;
    omp_lock_t lock;

public:
    LockStack() {
        head = nullptr;
        omp_init_lock(&lock);
    }

    ~LockStack() {
        omp_set_lock(&lock);
        while (head != nullptr) {
            Node* temp = head;
            head = head->next;
            delete temp;
        }
        omp_unset_lock(&lock);
        omp_destroy_lock(&lock);
    }

    void push(int value) {
        Node* new_node = new Node(value);
        omp_set_lock(&lock);
        new_node->next = head;
        head = new_node;
        omp_unset_lock(&lock);
    }

    std::optional<int> pop() {
        omp_set_lock(&lock);
        if (head == nullptr) {
            omp_unset_lock(&lock);
            return std::nullopt;
        }
        Node* temp = head;
        int value = temp->value;
        head = head->next;
        omp_unset_lock(&lock);
        delete temp;
        return value;
    }

    bool isEmpty() {
        omp_set_lock(&lock);
        bool empty = (head == nullptr);
        omp_unset_lock(&lock);
        return empty;
    }
};

#endif
